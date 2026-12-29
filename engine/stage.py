"""The director. Turns an episode into frames: sets, shots, walking, acting, props and camera.

usage: stage.py <episode_dir> [format] [--check t,t,t] [--plan] [--scale .6667] [--samples 8]
  --draft  small and rough at 12 frames a second, to test a video quickly
  --check  renders only those seconds, small, as check-*.png        --plan  works out timing and positions, renders nothing
Finished frames are skipped, so a stopped render continues. Delete frames-<format>/ after changing the performance."""
import argparse, json, pathlib, random, re, sys, time
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
P = argparse.ArgumentParser(); P.add_argument("ep"); P.add_argument("fmt", nargs="?", default="landscape"); P.add_argument("--check"); P.add_argument("--plan", action="store_true"); P.add_argument("--scale", type=float); P.add_argument("--samples", type=int, default=8); P.add_argument("--draft", action="store_true"); A = P.parse_args()
if A.draft: A.scale, A.samples = A.scale or .3, 4
ep = pathlib.Path(A.ep).resolve(); E = json.loads((ep / "episode.json").read_text()); S = json.loads((ep / "speech.json").read_text())
import base as B; theme = ROOT / "themes" / E["theme"]; T = B.use_theme(theme); sys.path.insert(1, str(theme))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import cast, props, rig
FILM = T.get("look") == "film"
if FILM: import cv2, numpy as np, filmset, plate
else: import sets
from base import Vector, clamp, cos, pi, rad, sin, smooth
import math

FPS, STEP = T["motion"]["fps"], 2 if A.draft else T["motion"].get("characterStep", 1); W, H = T["formats"][A.fmt]["size"]; tall = H > W; squeeze = T["formats"][A.fmt].get("squeeze", 1)
lead = E.get("lead", .4); dur = lead + S["duration"] + E.get("tail", 1.0); N = round(dur * FPS); norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())

def when(x):
    """A moment: seconds, "word", "word#2", "word+0.3", or "end-1". Capitals count unless #n is given; #n counts every use."""
    if isinstance(x, (int, float)): return float(x)
    m = re.fullmatch(r"(.+?)(?:#(\d+))?([+-][\d.]+)?", x); w, n, d = m[1], int(m[2] or 1), float(m[3] or 0)
    if w == "end": return dur + d
    hits = [q for q in S["words"] if norm(q["w"]) == norm(w)]
    same = [q for q in hits if q["w"].strip(".,!?;:'\"") == w.strip(".,!?;:'\"")]
    if not m[2] and same: return same[0]["s"] + lead + d - .08       # "One" starts a sentence; "one" does not
    if len(hits) < n: sys.exit(f"'{x}' is not in the script")
    return hits[n - 1]["s"] + lead + d - .08

MARK = {"far-left": (-3.0, .4), "left": (-1.55, 0), "center": (0, 0), "right": (1.55, 0), "far-right": (3.0, .4), "back-left": (-2.7, 3.0), "back": (0, 3.0), "back-right": (2.7, 3.0), "front": (0, -1.6), "off-left": (-7, .3), "off-right": (7, .3)}
def mark(m):
    if isinstance(m, str) and m not in MARK: sys.exit(f"unknown place '{m}'. Use one of: {', '.join(MARK)}")
    x, y = MARK[m] if isinstance(m, str) else m[:2]; return Vector((x * squeeze, y, 0))

# ---------- the persona and its journey
host = cast.build(E["character"], "film" if FILM else "model"); I = host.info; own = I.get("scale", 1.0); life = I.get("energy", 1.0); HOW = host.travel
legs = []; at, sc = mark(E["host"][0]["to"]), E["host"][0].get("scale", 1) * own; dist = 0.0
for i, k in enumerate(E["host"]):
    t0, to, s1 = when(k["at"]), mark(k.get("to", "center")) if "to" in k else at, k.get("scale", None); s1 = sc if s1 is None else s1 * own
    if i == 0 or k.get("cut"): legs.append((t0, t0, to, to, s1, s1, dist, "cut", k)); at, sc = to, s1; continue
    D = (to - at).length; sp = I.get("speed", 1.7) * (sc + s1) / 2; how = k.get("how", HOW if D > .15 else "stay"); t1 = t0 + k.get("dur", max(.55, D / sp)); legs.append((t0, t1, at, to, sc, s1, dist, how, k)); dist += D / ((sc + s1) / 2); at, sc = to, s1
legs.sort(key=lambda l: l[0])
def travel(u): a = .18; v = 1 / (1 - a); return v * u * u / (2 * a) if u < a else (1 - v * (1 - u) ** 2 / (2 * a) if u > 1 - a else v * (u - a / 2))
def where(t):
    """position, scale, moving amount, distance walked, direction, how, progress"""
    l = [q for q in legs if q[0] <= t + 1e-6] or legs[:1]; t0, t1, a, b, s0, s1, d0, how, k = l[-1]
    if t >= t1 or t1 == t0: return b, s1, 0, d0 + (b - a).length / ((s0 + s1) / 2), None, how, 1, t - t1
    u = travel((t - t0) / (t1 - t0)); return a.lerp(b, u), s0 + (s1 - s0) * smooth((t - t0) / (t1 - t0)), smooth(min(t - t0, t1 - t) / .22), d0 + (b - a).length / ((s0 + s1) / 2) * u, b - a, how, (t - t0) / (t1 - t0), 0

# ---------- shots, props, acts
shots = [{**s, "t": when(s["at"])} for s in E["shots"]]; shots.sort(key=lambda s: s["t"])
for s, n in zip(shots, shots[1:] + [{"t": dur}]): s["end"] = n["t"]
if FILM:
    SPEC = json.loads((theme / "places.json").read_text()); [sys.exit(f"unknown place '{s['set']}'. Use one of: {', '.join(SPEC)}") for s in shots if s["set"] not in SPEC]; ground = filmset.catcher()
places = {n: filmset.FilmSet(n, SPEC[n]) if FILM else sets.Set(n) for n in dict.fromkeys(s["set"] for s in shots)}
things = {}
for p in E.get("props", []):
    o = props.make(p["kind"], **p.get("options", {})); a = when(p["at"]); b = when(p["until"]) if "until" in p else dur + 9
    ks = [(when(x), v) for x, v in p["play"]] if "play" in p else [(a + .15, 0), (a + 1.8, 1)]; things[p.get("id", p["kind"])] = dict(o=o, a=a, b=b, ks=ks, pos=mark(p.get("where", "right")) + Vector((0, 0, p.get("lift", 0))), s=p.get("scale", 1), turn=p.get("turn", 0), carry=p.get("carry"), pin=p.get("cutIn"))
class Art:
    """A 2D illustration that stands at a spot in the scene. The 2D layer draws it; here it only has a position to look and point at."""
    def __init__(self, a): self.pos, self.h, self.a, self.b = mark(a.get("where", "right")) + Vector((0, 0, a.get("lift", 0))), a.get("height", 2.4), when(a["at"]), when(a["until"]) if "until" in a else dur + 9; self.focus = a.get("focus", .55)
    def point(self): return self.pos + Vector((0, 0, self.h * self.focus))
art = {a["id"]: Art(a) for a in E.get("art", [])}
def level(ks, t):
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return x + (y - x) * (t - a) / max(1e-6, b - a)
    return ks[-1][1]
acts = sorted(({**a, "t": when(a["at"])} for a in E["acts"]), key=lambda a: a["t"])
for a in acts:
    if a["mood"] not in rig.MOODS: sys.exit(f"unknown mood '{a['mood']}'. Use one of: {', '.join(rig.MOODS)}")
    if isinstance(a.get("aim"), str) and a["aim"].split(":")[0] not in things and a["aim"] not in art: sys.exit(f"aim: no prop with id '{a['aim']}'")
for a in acts: a["cut"] = "speed" not in a and any(l[7] == "cut" and l[0] > 0 and abs(l[0] - a["t"]) < .03 for l in legs)      # with a new shot the pose is already there
def spot(x): n, _, part = x.partition(":"); o = things[n]["o"]; return o.parts[part](o) if part else o.point()             # "lever" or one part of it, "lever:rock"
def target(a): x = a.get("aim"); return None if x is None else (art[x].point() if x in art else spot(x)) if isinstance(x, str) else Vector(x)
mix = lambda a, b, k: tuple(mix(x, y, k) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else ((b if k > .4 else a) if isinstance(a, str) else a + (b - a) * k)
def ease(x): x = clamp(x); c = .9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def acting(a):
    p = {**rig.DEF, **rig.MOODS[a["mood"]], **a.get("set", {})}; g = target(a)
    if g is not None:
        l = host.to_local(g); ang = math.degrees(math.atan2(l.x, -l.y)); up = math.degrees(math.atan2(l.z - host.hipZ - host.neck[2] - .4, math.hypot(l.x, l.y))); y = clamp(ang * .5, -42, 42); p["yaw"] = y; p["nod"] = clamp(-up * .4, -14, 14); p["look"] = (clamp((ang - y) / 26, -1, 1), clamp(up * .6 / 18, -1, 1)); p["_cam"] = 0; p["twist"] = clamp(ang * .14, -12, 12)
        if a.get("point", True): sd = "L" if l.x < 0 else "R"; p["hand" + sd] = host.aim(g, sd); p["grip" + sd] = a.get("grip", "point"); o_ = "R" if sd == "L" else "L"; p["hand" + o_] = a.get("set", {}).get("hand" + o_, (.26, -.80, .22)); p["grip" + o_] = "open"
    p["_hold"] = 0
    if "hold" in a:                                                  # both hands (or one) really on the thing
        g = spot(a["hold"]); s_ = a.get("spread", .13); w = Vector(a.get("side", (0, 1, 0))); p["_hold"] = 1
        for sd, k in (("L", -1), ("R", 1)):
            if a.get("hands", "both") in ("both", sd): p["hand" + sd] = host.aim(g + w * k * s_, sd); p["grip" + sd] = a.get("grip", "hold")
    p.setdefault("_cam", 1); return p
def blend(t, lag=0):
    p = acting(acts[0])
    for a in acts[1:]:
        if (t if a["cut"] else t - lag) >= a["t"]: k = 1 if a["cut"] else ease((t - lag - a["t"]) / a.get("speed", .40)); q = acting(a); p = {n: mix(p[n], q[n], k) for n in p}
    return p
SHAPE = dict(A=(.0, 1), B=(.16, 1.06), C=(.42, 1.04), D=(.85, 1.0), E=(.50, .82), F=(.26, .58), G=(.12, 1.0), H=(.42, .96), X=(0, 1))
def mouth(t):
    for c in S["mouth"]:
        if c["start"] <= t < c["end"]: return SHAPE[c["value"]]
    return SHAPE["X"]
R = random.Random(E.get("seed", 1)); blinks = []; x = .7
while x < dur + 1: blinks.append(x); x += R.choice([.28, 1.9, 2.6, 3.3, 4.1]) if blinks and R.random() < .9 else 2.2
glances = [(i * 1.3 + R.uniform(0, .6), R.uniform(-.16, .16), R.uniform(-.10, .10)) for i in range(int(dur) + 2)]
beats = [w["s"] + lead for w in S["words"] if len(norm(w["w"])) > 4]                    # longer words get a small gesture

def perform(t, eye):
    pos, s, am, d, way, how, u, since = where(t); rest = clamp(-pos.x * 5, -14, 14); face = next((l[8]["face"] for l in reversed(legs) if l[0] <= t and "face" in l[8]), rest); head = face
    if way is not None and way.length > .15: go = clamp(math.degrees(math.atan2(way.x, -way.y)), -68, 68) if way.y < 1.5 * abs(way.x) + .5 else math.copysign(110, way.x or 1); head = face + (go - face) * am
    host.place(pos, head, s); p = blend(t); late = blend(t, .07); [p.__setitem__(n, late[n]) for n in ("handL", "handR")]
    l = host.to_local(eye); ang = math.degrees(math.atan2(l.x, -l.y)); cam = p.pop("_cam"); y = clamp(ang * .62, -50, 50); p["yaw"] += y * cam; gl = [g for g in glances if g[0] <= t][-1:] or [(0, 0, 0)]
    p["look"] = (clamp(p["look"][0] + (ang - y) / 26 * cam + gl[0][1], -1.2, 1.2), clamp(p["look"][1] + gl[0][2], -1, 1)); ts = t - lead; a, b, c = mouth(ts - .035), mouth(ts), mouth(ts + .035); talk = 0
    if 0 <= ts < S["duration"]: p["open"], p["wide"] = (a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4; talk = p["open"]
    p["blink"] = max(p["blink"], max(clamp(1 - abs(t - x) / .085) for x in blinks) ** .7); p["look"] = (p["look"][0], p["look"][1] * (1 - 1.1 * min(1, 2 * p["blink"]))) if p["look"][1] > 0 else p["look"]; k = max([sin(pi * clamp((t - x + .10) / .42)) for x in beats if -.1 < t - x + .1 < .45] or [0]) * life
    p["tilt"] += 1.8 * sin(t * 1.3 + 1) + 1.2 * sin(t * 2.7); p["yaw"] += 2.6 * sin(t * .8); p["nod"] += -2.6 * k + 1.0 * sin(t * 1.9) - 1.5 * talk; p["brow"] += .28 * k; p["sway"] += .022 * sin(t * .75); p["lean"] += .8 * sin(t * .6 + 2) + 1.2 * k
    hands = (1 - .7 * am); p["handL"] = tuple(v + e * hands for v, e in zip(p["handL"], (.05 * k * sin(t * 3), .10 * k + .012 * sin(t * 1.7), .07 * k))); p["handR"] = tuple(v + e * hands for v, e in zip(p["handR"], (.05 * k, .08 * k + .012 * sin(t * 1.5 + 1), .06 * k * sin(t * 4 + 1))))
    for x in acts:
        e = t - x["t"]
        if x.get("hop") and 0 <= e < .75: p["squash"] += -.07 * sin(pi * clamp(e / .16)) if e < .16 else 0; q = clamp((e - .14) / .40); p["hop"] += .30 * sin(pi * q); p["squash"] += -.06 * sin(pi * clamp((e - .54) / .2)) if e > .54 else 0
        if x["mood"] == "wave" and 0 <= e < 1.9: w = .26 * sin(e * 13) * smooth(e / .3) * (1 - smooth((e - 1.5) / .4)); h = p["handL"]; p["handL"] = (h[0] + w, h[1], h[2])
    lift = 0
    if how == "fly" and am > 0: arc = sin(pi * u) ** .8; w = smooth(arc * 3); lift = min(.60, .22 * (way.length if way else 0)) * arc; f = .15 + .8 * sin(t * 2 * pi * 5); p["handL"] = mix(p["handL"], (.95, f, .05), w); p["handR"] = mix(p["handR"], (.95, f, .05), w); p["lean"] += 10 * w; am = 0
    elif how == "jump" and am > 0: arc = 4 * u * (1 - u); lift = .55 * arc; p["handL"] = mix(p["handL"], (.5, .5, .3), arc); p["handR"] = mix(p["handR"], (.5, .5, .3), arc); am = 0
    elif how == "glide": lift = 0
    if am > .05: w = .92 * am; p["handL"] = mix(p["handL"], (.12, -.92, .06), w); p["handR"] = mix(p["handR"], (.12, -.92, .06), w)
    if how in ("fly", "jump") and 0 < since < .25: p["squash"] -= .08 * sin(pi * since / .25)
    host.pose(p, ((d / (host.stride / .6)) % 1, am, lift), t); return pos, s

# ---------- camera
VIEW = {"wide": (11.0, 0, 3), "full": (8.6, 0, 2), "medium": (5.7, 0, 1.5), "close": (4.35, 0, 1), "low": (7.2, 0, -7), "high": (10, 0, 20), "side": (7.2, 28, 3), "two": (7, 0, 2), "prop": (6.0, 0, 4)}
cam = B.link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))); bpy.context.scene.camera = cam; cam.data.lens = 50; cam.data.sensor_width = 36
def shot(t): return [s for s in shots if s["t"] <= t + 1e-6][-1] if t >= shots[0]["t"] else shots[0]
def camera(t):
    s = shot(t); u = clamp((t - s["t"]) / (s["end"] - s["t"])); d, az, el = VIEW[s["view"]]; v = s["view"]; ts = [max(s["t"], t - .12 * i) for i in range(6)]; W_ = [where(x) for x in ts]; q = sum((w[0] for w in W_), Vector((0, 0, 0))) / 6; k = sum(w[1] for w in W_) / 6
    eye = (host.hipZ + host.neck[2] + .40) * k; th = things.get(s.get("on")) or next((x for x in things.values() if x["a"] < s["end"] - .2 and x["b"] > s["t"] + .2 and not x["carry"]), None) or next(({"pos": x.pos, "s": x.h / 2.1} for i, x in art.items() if s.get("on", i) == i and x.a < s["end"] - .2 and x.b > s["t"] + .2), None)
    if v == "wide": g = Vector((q.x * .22, .4, 1.75))
    elif v == "full": g = Vector((q.x * .65, q.y, eye * .66)); d *= max(.72, min(1.15, eye / 2.35))
    elif v in ("medium", "close", "low", "side"): g = Vector((q.x, q.y, eye * {"medium": .87, "close": .99, "low": .80, "side": .72}[v])); d *= max(.62, eye / 2.35)
    elif v == "high": g = Vector((q.x * .4, .5, 1.0))
    elif v == "two" and th: x = th["pos"]; g = Vector(((q.x + x.x) / 2, (q.y + x.y) / 2, max(1.25, eye * .64))); d = max(7.0, abs(q.x - x.x) * 1.45 + 4.6)
    elif v == "prop" and th: g = th["pos"] + Vector((0, 0, 1.02 * th["s"])); d *= max(.6, th["s"])
    else: g = Vector((q.x * .5, q.y, 1.4))
    if tall and v in ("wide", "two", "high", "full"): d *= {"wide": 1.12, "two": 1.18, "high": 1.1, "full": .95}[v]; g.z += .25 if v != "high" else 0
    g.x += s.get("shift", 0) * squeeze; g.z += s.get("rise", 0); e = u * u * (3 - 2 * u) * .5 + u * .5; m = s.get("move", "drift"); amt = s.get("amount", 1)
    if m == "push": d *= 1 - .15 * amt * e
    elif m == "pull": d *= 1 - .15 * amt * (1 - e)
    elif m == "orbit": az += (-13 + 26 * e) * amt
    elif m == "pan": g.x += (-.8 + 1.6 * e) * amt
    elif m == "crane": el += (13 - 13 * e) * amt; d *= 1.06 - .06 * e
    else: d *= 1 - .035 * e
    d *= s.get("zoom", 1); az += s.get("turn", 0) + .5 * sin(t * .6); el += .25 * sin(t * .8 + 1); o = Vector((sin(rad(az)) * cos(rad(el)), -cos(rad(az)) * cos(rad(el)), sin(rad(el)))) * d; pos = g + o; pos.z = max(.28, pos.z); cam.location = pos; cam.rotation_euler = (g - pos).to_track_quat("-Z", "Y").to_euler()
    camera.focus = (pos - Vector((q.x, q.y, eye))).length if v != "prop" else (pos - g).length; camera.stop = {"wide": .75, "full": .95, "medium": 1.35, "close": 1.7, "low": 1.0, "high": .7, "side": 1.1, "two": 1.0, "prop": 1.3}[v]; D = cam.data.dof; D.use_dof = not FILM and places[s["set"]].blur and v in ("medium", "close", "prop", "low", "two"); D.focus_distance = (pos - Vector((q.x, q.y - .3, eye))).length if v != "prop" else (pos - g).length; D.aperture_fstop = .55 if v in ("medium", "close", "prop") else .9; return s, pos

live = None
def frame(t):
    global live; s, eye = camera(t)
    if hasattr(host, "geo"):                                         # the finest face detail only where it can be seen
        for o in host.geo.values():
            for m in o.modifiers:
                if m.type == "SUBSURF" and m.render_levels != (lv := 2 if s["view"] == "close" else 1): m.render_levels = lv
    if s["set"] != live: [p.show(n == s["set"]) for n, p in places.items()]; live = s["set"]
    places[live].update(t); [setattr(h["o"], "k", clamp(level(h["ks"], t))) for h in things.values()]; perform(t, eye); bpy.context.view_layer.update()
    for h in things.values():
        o = h["o"]; on = h["a"] <= t < h["b"]; o.show(on)
        if not on: continue
        z = props.pop(clamp((t - h["a"]) / .45)) * (1 - smooth((t - h["b"] + .22) / .22)); z = z if not h["pin"] else 1
        if h["carry"]: q = host.hands[0 if h["carry"] == "L" else 1].e.matrix_world.translation if host.hands else host.wings[0].matrix_world @ Vector((0, 0, -.8)); o.place(q + Vector((0, 0, .03)), h["s"])
        else: o.place(h["pos"], h["s"], h["turn"])
        o.size(z); o.update(clamp(level(h["ks"], t)), t)

from bpy_extras.object_utils import world_to_camera_view as wcv
def plan():
    """Where things are on screen, and when sounds happen, for the 2D layer and the mix."""
    A_ = {"fps": FPS, "every": 2, "host": [], "props": {k: [] for k in things}, "art": {k: [] for k in art}}; last = None; steps = []; sc_ = bpy.context.scene
    for f in range(0, N, 2):
        t = f / FPS; s, eye = camera(t); pos, k, am, d, way, how, u, since = where(t); bpy.context.view_layer.update(); xy = lambda w: (lambda c: [round(c.x * W, 1), round((1 - c.y) * H, 1)])(wcv(sc_, cam, w))
        A_["host"].append(xy(pos + Vector((0, 0, (host.hipZ + host.neck[2] + .45) * k))))
        for n, h in things.items(): h["o"].place(h["pos"], h["s"]); h["o"].update(clamp(level(h["ks"], t)), t); A_["props"][n].append(xy(h["o"].point()) + xy(h["pos"] + Vector((0, 0, h["o"].top * h["s"]))))
        for n, h in art.items(): c0, c1 = xy(h.pos), xy(h.pos + Vector((0, 0, 1))); A_["art"][n].append(c0 + [round(math.dist(c0, c1), 2)])
        if how == "walk" and am > .3: n = int(d / (host.stride / .6) * 2); steps.append(round(t, 2)) if last is not None and n != last else None; last = n
    A_["steps"] = steps; A_["pops"] = [round(h["a"], 2) for h in things.values() if not h["pin"]]; A_["sounds"] = {n: SPEC[n].get("sound", "indoor") for n in places} if FILM else {}; A_["cuts"] = [[round(s["t"], 3), s.get("cut", "cut")] for s in shots[1:]]; A_["sets"] = [[round(s["t"], 3), round(s["end"], 3), s["set"]] for s in shots]; A_["hops"] = [round(a["t"] + .1, 2) for a in acts if a.get("hop")]; A_["dur"] = round(dur, 3); A_["lead"] = lead
    A_["wings"] = [[round(l[0], 2), round(l[1], 2)] for l in legs if l[7] == "fly"]; (ep / f"plan-{A.fmt}.json").write_text(json.dumps(A_))

sc_ = bpy.context.scene; r = sc_.render; c = sc_.cycles; big = A.scale or (.36 if A.check else T.get("renderScale", .6667)); r.engine = "CYCLES"; c.samples = A.samples; c.use_denoising = True; c.denoising_quality = "FAST"; c.denoising_prefilter = "ACCURATE"; c.use_light_tree = False; c.use_adaptive_sampling = False
c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True; sc_.cycles_curves.shape = "RIBBONS"; r.resolution_x = round(W * big / 2) * 2; r.resolution_y = round(H * big / 2) * 2; r.image_settings.compression = 20
sc_.view_settings.view_transform = "AgX"; sc_.view_settings.look = "AgX - Medium High Contrast" if FILM else "AgX - Punchy"; sc_.view_settings.exposure = T.get("exposure", .4)
if FILM: r.film_transparent = True; r.image_settings.color_mode = "RGBA"; c.max_bounces = 4; c.diffuse_bounces = 2; c.samples = 5 if A.draft else A.samples
def blossom(n, seed=5):
    """A few real-coloured leaves drifting down through the scene."""
    q = random.Random(seed); L = [B.leaf("fall", q.uniform(.11, .17), .045, q.uniform(.6, 1.6), B.mat(q.choice(["D9952B", "C9772A", "B9A23A", "E0B23C"]), .6)) for _ in range(n)]; K = [(q.uniform(-5, 5), q.uniform(.5, 5), q.uniform(0, 7), q.uniform(.45, .8), q.uniform(0, 6)) for _ in L]
    def f(t):
        for o, (x, y, z, v, w) in zip(L, K): h = 5.4 - ((z + v * t) % 7); o.location = (x + .5 * sin(t * 1.1 + w) + .18 * t, y + .3 * cos(t * .9 + w), h); o.rotation_euler = (t * 1.3 + w, 1.1 * sin(t * 1.7 + w), t * .8 + w); B.visible(o, h > .06)
    return L, f
falls = {n: blossom(SPEC[n]["leaves"]) for n in places if SPEC[n].get("leaves")} if FILM else {}
def dust(im, t, n, seed=3):
    """Specks of dust catching the light, out of focus."""
    q = np.random.default_rng(seed); h, w = im.shape[:2]; k = h / 1080; lay = np.zeros((h // 2, w // 2), np.float32)
    for x, y, r, s, p, a in q.random((n, 6)): X = (x + .015 * np.sin(t * .5 + p * 6) + .010 * t * (s - .3)) % 1; Y = (y - .012 * t * s + .02 * np.sin(t * .7 + p * 9)) % 1; cv2.circle(lay, (int(X * w / 2 * 8), int(Y * h / 2 * 8)), int((1.2 + 7 * r ** 3) * k * 8 / 2), float(.10 + .22 * a) * (.6 + .4 * np.sin(t * 1.4 + p * 12)) / (1 + 3 * r), -1, cv2.LINE_AA, 3)
    g = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.1 * k), (w, h))[..., None]; return np.clip(im + g * np.array([150, 215, 255], np.float32), 0, 255).astype(np.uint8)
def soles(W_, H_):
    """Where each shoe meets the ground on screen: [(outline, size, how close to the ground 0-1)]. Close contact is what keeps feet from looking afloat."""
    if "shoe" not in getattr(host, "layers", {}): return []
    o, v, w = host.layers["shoe"]; q = np.empty(len(v) * 3, np.float32); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); M = np.array(o.matrix_world); q = q @ M[:3, :3].T + M[:3, 3]; out = []
    for sd in (w[:, [host.bod_ix("footL"), host.bod_ix("toeL")]].sum(1) > .5, w[:, [host.bod_ix("footR"), host.bod_ix("toeR")]].sum(1) > .5):
        f = q[sd]; low = f[f[:, 2] < f[:, 2].min() + .05]; near = clamp(1 - (float(f[:, 2].min()) - .01) / .22)
        if near <= 0 or len(low) < 8: continue
        c = low.mean(0); low = c + (low - c) * 1.05; p = [wcv(sc_, cam, Vector((x, y, 0))) for x, y in low[::max(1, len(low) // 160), :2]]
        if min(k.z for k in p) > .1: out.append((np.array([(k.x * W_, (1 - k.y) * H_) for k in p], np.float32), near))
    return out
def finish(cg, dst, t, W_, H_):
    s = shot(t); z = places[s["set"]]; bg = z.picture(cam, W_, H_, camera.focus, camera.stop, t); im = cv2.imread(str(cg), -1).astype(np.float32); al = im[..., 3:] / 255; im = cv2.resize(np.concatenate([im[..., :3] * al, im[..., 3:]], -1), (W_, H_), interpolation=cv2.INTER_CUBIC); im = np.clip(np.concatenate([im[..., :3] / np.maximum(im[..., 3:] / 255, 1e-3), im[..., 3:]], -1), 0, 255); bg = plate.contact(bg, soles(W_, H_)); out = plate.merge(im, bg, seed=int(t * 1000)); m = SPEC[s["set"]].get("motes", 0); out = dust(out, t, m) if m else out; cv2.imwrite(str(dst), out, [cv2.IMWRITE_PNG_COMPRESSION, 2])

plan(); print(f"{E['character']}: {dur:.2f}s, {N // STEP} frames, {len(shots)} shots, {len(things)} props", flush=True)
if A.plan: sys.exit()
if A.check: jobs = [(float(x), ep / f"check-{A.fmt}-{i:02d}.png") for i, x in enumerate(A.check.split(","))]; [q.unlink() for q in ep.glob(f"check-{A.fmt}-*.png")]
else: out = ep / f"frames-{A.fmt}{'-draft' if A.draft else ''}"; out.mkdir(exist_ok=True); jobs = [((f - 1) / FPS, out / f"f{f:05d}.png") for f in range(1, N + 1, STEP)]
ready = False
for i, (t, dst) in enumerate(jobs):
    if dst.exists(): ready = False; continue
    a = time.time()
    if getattr(host, "runup", 0) and not (i and t - jobs[i - 1][0] < .1 and ready): host.t1 = None; [frame(max(0, t - k / 24)) for k in range(host.runup, 0, -1)]
    if any(l[7] == "cut" and t - 1 / FPS < l[0] <= t for l in legs) and hasattr(host, "t1"): host.t1 = None                        # clothes settle afresh in a new shot
    ready = True; frame(t)
    if FILM:
        for n, (L, f) in falls.items(): [B.visible(o, n == live) for o in L]; f(t) if n == live else None
        tmp = ep / f"_cg-{A.fmt}.png"; r.filepath = str(tmp); bpy.ops.render.render(write_still=True); q = .5 if A.check or A.draft else 1; finish(tmp, dst, t, int(W * q), int(H * q)); tmp.unlink()
    else: r.filepath = str(dst); bpy.ops.render.render(write_still=True)
    print(f"RESULT {i + 1}/{len(jobs)} {time.time() - a:.1f}s", flush=True)
