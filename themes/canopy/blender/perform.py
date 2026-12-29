"""Animate Momo for an episode. usage: perform.py <episode_dir> <format> [--check f,f,f] [--scale .6667] [--samples 10]
Finished frames are skipped, so an interrupted render resumes. Delete the frames folder after changing the performance."""
import argparse, json, math, pathlib, sys, time; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy, canopy as K
P = argparse.ArgumentParser(); P.add_argument("ep"); P.add_argument("fmt"); P.add_argument("--check"); P.add_argument("--scale", type=float, default=.6667); P.add_argument("--samples", type=int, default=10); A = P.parse_args()
ep = pathlib.Path(A.ep).resolve(); E = json.loads((ep / "episode.json").read_text()); S = json.loads((ep / "speech.json").read_text())
M = K.THEME["motion"]; FPS, STEP = M["fps"], M["characterStep"]; lead = E.get("lead", .35); dur = lead + S["duration"] + E.get("tail", .9); N = round(dur * FPS); sin = math.sin

DEF = dict(open=0, wide=1, blink=0, look=(0, 0), brow=0, browTilt=0, squint=0, yaw=0, tilt=0, nod=0, lean=0, hop=0, squash=0, wingL=0, wingR=0, wingFwd=0, tail=0)
def at(b):
    if "word" in b:
        hits = [w for w in S["words"] if w["w"].strip(".,!?").lower() == b["word"].lower()]
        if not hits: sys.exit(f"beat word not in script: {b['word']}")
        return hits[b.get("nth", 1) - 1]["s"] + lead - .1
    return b["at"]
beats = sorted(((at(b), {**DEF, **K.MOODS[b["mood"]], **b.get("set", {})}, b) for b in E["beats"]), key=lambda x: x[0])
mix = lambda a, b, k: tuple(mix(x, y, k) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * k
def ease(x):                                             # quick move with a small overshoot, then settle
    x = max(0, min(1, x)); c = 1.4; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def base(t, lag=0):
    p = dict(beats[0][1])
    for t0, q, _ in beats[1:]:
        k = ease((t - lag - t0) / .42)
        if t - lag > t0: p = {n: mix(p[n], q[n], k) for n in p}
    return p
SHAPE = dict(A=(.02, 1), B=(.22, 1.05), C=(.5, 1.05), D=(.9, 1), E=(.55, .85), F=(.35, .65), G=(.2, 1), H=(.5, 1), X=(0, 1))
def mouth(t):
    for c in S["mouth"]:
        if c["start"] <= t < c["end"]: return SHAPE[c["value"]]
    return SHAPE["X"]
def blink(t): return max([max(0, 1 - abs(t - x) / .1) for x in [.9 + 2.7 * i + .5 * sin(i * 7) for i in range(int(dur / 2) + 2)]])

K.start(); F = K.THEME["formats"][A.fmt]; x = F["host"][0]
K.forest(stage_x=x); K.light((x, 0, 1.2)); cam = K.camera(A.fmt); K.quality(A.fmt, A.scale, A.samples); m = K.Momo(F["host"])
def frame(f):
    t = (f - 1) / FPS; ts = t - lead; p = base(t); late = base(t, .07)
    for n in ("wingL", "wingR", "wingFwd"): p[n] = late[n]                       # head leads, wings follow
    p["tail"] = base(t, .14)["tail"] + 7 * sin(t * 2.6) + 3 * sin(t * 4.1 + 1)   # the motmot tail swing
    speaking = 0 <= ts < S["duration"]; a, b, c = mouth(ts - .04), mouth(ts), mouth(ts + .04)
    o = (a[0] + 2 * b[0] + c[0]) / 4
    if speaking: p["open"], p["wide"] = o, (a[1] + 2 * b[1] + c[1]) / 4
    p["blink"] = max(p["blink"], blink(t)); talk = o if speaking else 0
    p["tilt"] += 2.2 * sin(t * 1.9) + 1.4 * sin(t * 3.3 + 1); p["yaw"] += 3 * sin(t * 1.1); p["nod"] += -3.5 * talk + 1.2 * sin(t * 2.7)
    p["squash"] += .012 * sin(t * 3.4) + .015 * talk; p["wingL"] += 5 * talk * sin(t * 9); p["wingR"] += 5 * talk * sin(t * 9 + .8)
    for t0, _, b in beats:
        if b.get("hop") and 0 <= t - t0 < .5: k = (t - t0) / .5; p["hop"] += .28 * math.sin(math.pi * k); p["squash"] += .10 * sin(2 * math.pi * k)
    m.pose(**p); L = F["camera"]; push = E.get("push", .07) * t / dur; cam.location = (L[0] + (x - L[0]) * push * .5, L[1] * (1 - push), L[2])
out = ep / f"frames-{A.fmt}"; out.mkdir(exist_ok=True)
fr = [int(i) for i in A.check.split(",")] if A.check else range(1, N + 1, STEP)
print(f"{len(fr)} frames, {dur:.2f}s", flush=True)
for f in fr:
    dst = out / f"{'check' if A.check else 'f'}{f:05d}.png"
    if dst.exists() and not A.check: continue
    t0 = time.time(); frame(f); bpy.context.scene.render.filepath = str(dst); bpy.ops.render.render(write_still=True); print(f"RESULT {f}/{N} {time.time() - t0:.1f}s", flush=True)
