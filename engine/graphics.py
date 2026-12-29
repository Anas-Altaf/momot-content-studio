"""The 2D layer: subtitles, diagrams, labels that follow props, and the leaf wipe.
usage: graphics.py <episode_dir> <format>     needs speech.json, plan-<format>.json and host-<format>.mp4"""
import html, json, math, pathlib, re, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; ep, fmt = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
E, S, P = (json.loads((ep / f).read_text()) for f in ("episode.json", "speech.json", f"plan-{fmt}.json")); T = json.loads((ROOT / "themes" / E["theme"] / "theme.json").read_text()); C = {k: "#" + v for k, v in T["color"].items()}
W, H = T["formats"][fmt]["size"]; u = min(W, H) / 1080; tall = H > W; lead, dur = P["lead"], P["dur"]; esc = html.escape; norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
def when(x):
    if isinstance(x, (int, float)): return float(x)
    m = re.fullmatch(r"(.+?)(?:#(\d+))?([+-][\d.]+)?", x); w, n, d = m[1], int(m[2] or 1), float(m[3] or 0)
    if w == "end": return dur + d
    hits = [q for q in S["words"] if norm(q["w"]) == norm(w)]
    if len(hits) < n: sys.exit(f"'{x}' is not in the script")
    return hits[n - 1]["s"] + lead + d - .08
body, js, pings, track = [], [], [], [4]
def clip(id_, a, b, inner, cls="", tr=None):
    a, b = max(0, a), min(dur, b); track[0] += 1; body.append(f'<div id="{id_}" class="clip {cls}" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{tr or track[0]}"><div id="{id_}-in" class="in">{inner}</div></div>')
    if b < dur - .05: js.append(f'tl.to("#{id_}-in",{{opacity:0,y:{-18 * u:.0f},duration:.18,ease:"power2.in"}},{b - .19:.3f});')
def tw(sel, frm, to, at, d=.4, ease="back.out(1.7)"):
    f = lambda o: ",".join(f"{k}:{json.dumps(v)}" for k, v in o.items()); js.append(f'tl.fromTo("{sel}",{{{f(frm)}}},{{{f(to)},duration:{d},ease:"{ease}"}},{max(0, at):.3f});')
def pop(sel, at): tw(sel, {"scale": 0, "opacity": 0}, {"scale": 1, "opacity": 1}, at); pings.append(round(at, 2))

# ---------- icons: simple solid shapes on a 100 x 100 grid
rays = "".join(f'<rect x="46.5" y="3" width="7" height="16" rx="3.5" transform="rotate({a} 50 50)"/>' for a in range(0, 360, 45))
teeth = "".join(f'<rect x="42" y="6" width="16" height="20" rx="4" transform="rotate({a} 50 50)"/>' for a in range(0, 360, 45))
ICON = {
    "sun": ("marigold", f'<circle cx="50" cy="50" r="22"/>{rays}'), "drop": ("3E9BD8", '<path d="M50 8C34 34 22 46 22 63a28 28 0 0 0 56 0C78 46 66 34 50 8z"/><path d="M36 62a14 14 0 0 0 12 15" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".75"/>'),
    "wind": ("turquoise", '<g fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round"><path d="M12 38H60a13 13 0 1 0-13-13"/><path d="M12 56H76a13 13 0 1 1-13 13"/><path d="M12 74H42a10 10 0 1 1-10 10"/></g>'),
    "cube": ("cinnamon", '<path d="M50 10 86 30v40L50 90 14 70V30z"/><path d="M14 30 50 50 86 30M50 50v40" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" opacity=".7"/>'), "leaf": ("leaf", '<path d="M16 84C10 40 40 12 88 12c0 48-26 78-72 72z"/><path d="M18 82 66 34" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>'),
    "bulb": ("marigold", '<path d="M50 8a30 30 0 0 0-18 54c5 4 7 8 7 13h22c0-5 2-9 7-13A30 30 0 0 0 50 8z"/><rect x="39" y="79" width="22" height="6" rx="3"/><rect x="43" y="88" width="14" height="6" rx="3"/>'), "coin": ("marigold", '<circle cx="50" cy="50" r="38"/><circle cx="50" cy="50" r="27" fill="none" stroke="#fff" stroke-width="5" opacity=".75"/>'),
    "clock": ("teal", '<circle cx="50" cy="50" r="38"/><path d="M50 28v23l15 10" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'), "gear": ("teal", f'{teeth}<circle cx="50" cy="50" r="31"/><circle cx="50" cy="50" r="12" fill="#fff"/>'),
    "heart": ("cinnamon", '<path d="M50 86C16 62 10 44 14 30c5-17 27-19 36-3 9-16 31-14 36 3 4 14-2 32-36 56z"/>'), "star": ("marigold", '<path d="m50 8 13 27 29 4-21 21 5 30-26-14-26 14 5-30L8 39l29-4z"/>'), "check": ("leaf", '<circle cx="50" cy="50" r="40"/><path d="m31 51 13 14 26-29" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'),
    "cross": ("cinnamon", '<circle cx="50" cy="50" r="40"/><path d="m36 36 28 28m0-28L36 64" stroke="#fff" stroke-width="9" stroke-linecap="round"/>'), "person": ("teal", '<circle cx="50" cy="30" r="19"/><path d="M14 88c2-24 16-34 36-34s34 10 36 34z"/>'), "chart": ("turquoise", '<rect x="12" y="54" width="19" height="34" rx="5"/><rect x="40" y="34" width="19" height="54" rx="5"/><rect x="68" y="12" width="19" height="76" rx="5"/>'),
    "globe": ("3E9BD8", '<circle cx="50" cy="50" r="40"/><g fill="none" stroke="#fff" stroke-width="5" opacity=".75"><path d="M10 50h80"/><ellipse cx="50" cy="50" rx="17" ry="40"/></g>'), "lock": ("forest", '<rect x="18" y="44" width="64" height="46" rx="10"/><path d="M32 44V32a18 18 0 0 1 36 0v12" fill="none" stroke="currentColor" stroke-width="9"/>'), "book": ("cinnamon", '<path d="M50 24C38 14 22 13 10 16v62c12-3 28-2 40 8 12-10 28-11 40-8V16c-12-3-28-2-40 8z"/><path d="M50 26v58" stroke="#fff" stroke-width="5" opacity=".7"/>'),
    "flag": ("cinnamon", '<rect x="18" y="8" width="8" height="84" rx="4"/><path d="M28 14c18-8 32 8 56 0v38c-24 8-38-8-56 0z"/>'), "tree": ("leaf", '<path d="M44 60h12v32H44z" fill="#7A4A2E"/><circle cx="50" cy="38" r="30"/>'), "chat": ("turquoise", '<path d="M14 16h72a8 8 0 0 1 8 8v40a8 8 0 0 1-8 8H46L26 90V72H14a8 8 0 0 1-8-8V24a8 8 0 0 1 8-8z"/>'), "phone": ("forest", '<rect x="28" y="6" width="44" height="88" rx="10"/><rect x="34" y="18" width="32" height="58" rx="3" fill="#fff" opacity=".85"/>')}
def icon(n):
    if n not in ICON: sys.exit(f"unknown icon '{n}'. Use one of: {', '.join(ICON)}")
    c, s = ICON[n]; c = C.get(c, "#" + c); return f'<svg class="ic" viewBox="0 0 100 100" style="color:{c}" fill="{c}">{s}</svg>'
def place(side, w):
    """Where a graphic sits. In tall formats everything goes above the character."""
    if tall or W == H: return f"left:0;width:100%;top:{H * (.10 if tall else .06):.0f}px;justify-content:center"
    x = {"left": W * .05, "right": W * .95 - w * u, "center": (W - w * u) / 2, "top": (W - w * u) / 2}[side]; return f"left:{x:.0f}px;width:{w * u:.0f}px;" + (f"top:{H * .08:.0f}px" if side == "top" else "top:0;height:86%;align-items:center") + ";justify-content:center"

def flow(g, i, a, b):
    """items: [icon, text, when]. joins: the signs between them."""
    n = len(g["items"]); J = g.get("joins") or ["→"] * (n - 1); h = '<div class="flow">'; w = min(1040, n * 262)
    for k, (ic, tx, at) in enumerate(g["items"]):
        if k: h += f'<div class="join" id="g{i}j{k}">{esc(J[k - 1])}</div>'; tw(f"#g{i}j{k}", {"opacity": 0, "scale": .3}, {"opacity": 1, "scale": 1}, when(at) - .06, .25)
        h += f'<div class="node" id="g{i}n{k}"><div class="disc">{icon(ic)}</div><b>{esc(tx)}</b></div>'; pop(f"#g{i}n{k}", when(at))
    return h + "</div>", w
def checklist(g, i, a, b):
    h = f'<div class="card list">' + (f'<h3>{esc(g["title"])}</h3>' if "title" in g else "")
    for k, (tx, at) in enumerate(g["items"]): h += f'<div class="row" id="g{i}r{k}">{icon(g.get("icon", "check"))}<span>{esc(tx)}</span></div>'; tw(f"#g{i}r{k}", {"opacity": 0, "x": -40 * u}, {"opacity": 1, "x": 0}, when(at), .35, "power3.out"); tw(f"#g{i}r{k} svg", {"scale": 0}, {"scale": 1}, when(at) + .1); pings.append(round(when(at), 2))
    return h + "</div>", 760
def compare(g, i, a, b):
    h = '<div class="cmp">'
    for k, s in enumerate(("left", "right")): d = g[s]; h += f'<div class="card" id="g{i}c{k}">{icon(d["icon"])}<h3>{esc(d["title"])}</h3>' + "".join(f"<p>{esc(x)}</p>" for x in d.get("items", [])) + "</div>"; pop(f"#g{i}c{k}", when(d["at"]))
    return h + "</div>", 960
def counter(g, i, a, b):
    t0, d = when(g.get("from_at", g["at"])), g.get("time", 1.4); f, t = g.get("from", 0), g["to"]; dp = g.get("decimals", 0); pop(f"#g{i}k", a + .02)
    js.append(f'{{const o={{v:{f}}},e=document.querySelector("#g{i}v");tl.to(o,{{v:{t},duration:{d},ease:"power2.out",onUpdate:()=>{{e.textContent=o.v.toLocaleString("en-US",{{minimumFractionDigits:{dp},maximumFractionDigits:{dp}}})}}}},{t0:.3f});}}'); return f'<div class="card num" id="g{i}k"><div>{esc(g.get("prefix", ""))}<span id="g{i}v">{f}</span>{esc(g.get("suffix", ""))}</div><p>{esc(g.get("text", ""))}</p></div>', 640
def cycle(g, i, a, b):
    n = len(g["items"]); R = 250; h = f'<div class="cyc" style="width:{720 * u:.0f}px;height:{720 * u:.0f}px"><svg viewBox="-360 -360 720 720">'
    for k in range(n):
        x, y = 2 * math.pi * (k + .27) / n - math.pi / 2, 2 * math.pi * (k + .73) / n - math.pi / 2; p = lambda t, r=R: f"{r * math.cos(t):.1f} {r * math.sin(t):.1f}"; h += f'<g id="g{i}a{k}"><path d="M{p(x)}A{R} {R} 0 0 1 {p(y)}" fill="none" stroke="{C["cream"]}" stroke-width="13" stroke-linecap="round"/><path d="M{p(y - .13, R + 26)}L{p(y + .05)}L{p(y - .13, R - 26)}" fill="none" stroke="{C["cream"]}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></g>'
    h += "</svg>"
    for k, (ic, tx, at) in enumerate(g["items"]): q = 2 * math.pi * k / n - math.pi / 2; h += f'<div class="node cy" id="g{i}n{k}" style="left:{(360 + R * math.cos(q)) * u:.0f}px;top:{(360 + R * math.sin(q)) * u:.0f}px"><div class="disc">{icon(ic)}</div><b>{esc(tx)}</b></div>'; pop(f"#g{i}n{k}", when(at)); tw(f"#g{i}a{k}", {"opacity": 0}, {"opacity": 1}, when(at) + .3, .3, "none")
    return h + "</div>", 760
def title(g, i, a, b): pop(f"#g{i}t", a + .03); return f'<div class="ttl" id="g{i}t"><h1>{esc(g["text"])}</h1>' + (f'<p>{esc(g["sub"])}</p>' if "sub" in g else "") + "</div>", 1000
def label(g, i, a, b):
    """A tag that stays on a prop while the camera moves."""
    K = P["props"][g["on"]]; fr = lambda t: K[max(0, min(len(K) - 1, round(t * P["fps"] / P["every"])))]; off = g.get("rise", 66) * u; pts = [(t, fr(t)) for t in [a + .125 * k for k in range(int((b - a) / .125) + 1)]]; clampx = lambda x: max(230 * u, min(W - 230 * u, x)); clampy = lambda y: max(90 * u, y)
    q = pts[0][1]; js.append(f'tl.set("#g{i}l",{{x:{clampx(q[2]):.0f},y:{clampy(q[3] - off):.0f}}},{a:.3f});'); [js.append(f'tl.to("#g{i}l",{{x:{clampx(p[2]):.1f},y:{clampy(p[3] - off):.1f},duration:.125,ease:"none"}},{t - .125:.3f});') for t, p in pts[1:]]; pop(f"#g{i}p", a + .03); return f'<div class="lab" id="g{i}l"><div class="pill" id="g{i}p">{esc(g["text"])}<i></i></div></div>', None
def art(a, i):
    """A drawn illustration (episodes/<name>/art/*.svg) pinned to a spot in the scene and animated to the words."""
    svg = re.sub(r"<\?xml.*?\?>", "", (ep / "art" / a["file"]).read_text()).strip(); vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', svg)[1].split()]; svg = re.sub(r'\bid="([^"]+)"', rf'id="q{i}-\1"', svg); svg = re.sub(r"url\(#([^)]+)\)", rf"url(#q{i}-\1)", svg); svg = re.sub(r'href="#([^"]+)"', rf'href="#q{i}-\1"', svg)
    t0, t1 = max(0, when(a["at"])), min(dur, when(a["until"]) if "until" in a else dur); K = P["art"][a["id"]]; st = P["every"] / P["fps"]; k0 = min(len(K) - 1, int(t0 / st) + 1); h = a.get("height", 2.4) * K[k0][2]; w = h * vb[2] / vb[3]; s0 = K[k0][2]; sel = f"#a{i}p"; last = None; js.append(f'tl.set("{sel}",{{x:{K[k0][0]},y:{K[k0][1]},scale:1}},0);')
    for k in range(max(0, int(t0 / st) - 1), min(len(K), int(t1 / st) + 2)):
        x, y, s = K[k]; to = f"x:{x},y:{y},scale:{s / s0:.4f}"; jump = last and math.hypot(x - last[0], y - last[1]) > 70 * u; cut_ = next((q for q, _ in P["cuts"] if (k - 1) * st < q <= k * st + .001), None); ts = max(0, cut_ - .03 if cut_ is not None else k * st - .02); js.append(f'tl.set("{sel}",{{{to}}},{ts:.3f});' if last is None or jump or cut_ is not None else f'tl.to("{sel}",{{{to},duration:{st:.4f},ease:"none"}},{(k - 1) * st:.3f});'); last = (x, y)
    track[0] += 1; floor = "" if a.get("lift") or a.get("shadow") is False else f'<div class="floor" style="width:{w * .86:.0f}px;height:{h * .075:.0f}px;margin-left:{-w * .43:.0f}px;top:{-h * .035:.0f}px"></div>'; body.append(f'<div id="a{i}" class="clip arts" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{track[0]}" data-layout-allow-overflow><div class="pin" id="a{i}p">{floor}<div class="cut" id="a{i}c" style="width:{w:.0f}px;height:{h:.0f}px;left:{-w / 2:.0f}px;top:{-h:.0f}px">{svg}</div></div></div>')
    if a.get("enter", "pop") == "pop": js.append(f'tl.fromTo("#a{i}c",{{scale:.35,opacity:0,transformOrigin:"50% 100%"}},{{scale:1,opacity:1,duration:.55,ease:"back.out(1.5)"}},{t0:.3f});'); pings.append(round(t0 + .05, 2))
    if t1 < dur - .05 and not a.get("cutOut"): js.append(f'tl.to("#a{i}c",{{scale:.7,opacity:0,duration:.22,ease:"power2.in"}},{t1 - .23:.3f});')
    for z in a.get("steps", []):
        t, how = when(z["at"]), z["how"]; ids = z["show"] if isinstance(z["show"], list) else [z["show"]]; o = z.get("origin", "50% 100%")
        for n, d_ in enumerate(ids):
            q = f"#q{i}-{d_}"; tt = t + n * z.get("gap", .12); D = z.get("dur"); end = max(.2, t1 - tt)
            if how == "draw": js.append(f'document.querySelectorAll("{q} path,{q} line,{q} circle,path{q}").forEach((p,j)=>{{const L=p.getTotalLength()+2;p.style.strokeDasharray=L;tl.fromTo(p,{{strokeDashoffset:L,opacity:0}},{{strokeDashoffset:0,duration:{D or .8},ease:"power2.inOut"}},{tt:.3f}+j*{z.get("each", .05)});tl.set(p,{{opacity:1}},{tt + .01:.3f}+j*{z.get("each", .05)});}});')
            elif how == "grow": tw(q, {"scaleY": 0, "scaleX": .4, "transformOrigin": o}, {"scaleY": 1, "scaleX": 1}, tt, D or .8, z.get("ease", "power3.out"))
            elif how == "pop": tw(q, {"scale": 0, "opacity": 0, "transformOrigin": o if "origin" in z else "50% 50%"}, {"scale": 1, "opacity": 1}, tt, D or .5, "back.out(2)"); pings.append(round(tt, 2)) if n < 6 and z.get("ping", True) else None
            elif how == "fade": tw(q, {"opacity": 0}, {"opacity": z.get("to", 1)}, tt, D or .5, "power1.out")
            elif how == "hide": tw(q, {"opacity": 1}, {"opacity": 0}, tt, D or .3, "power1.in") if False else js.append(f'tl.to("{q}",{{opacity:0,duration:{D or .3}}},{tt:.3f});')
            elif how == "fall": tw(q, {"y": -z.get("by", 260), "opacity": 0}, {"y": 0, "opacity": 1}, tt, D or .55, "power2.in"); js.append(f'tl.to("{q}",{{scale:0,opacity:0,transformOrigin:"50% 100%",duration:.14}},{tt + (D or .55):.3f});') if z.get("splash", True) else None
            elif how == "rise": tw(q, {"y": z.get("by", 60), "opacity": 0}, {"y": 0, "opacity": 1}, tt, D or .7, "power3.out")
            elif how == "fly": js.append(f'tl.fromTo("{q}",{{x:{z.get("x", 0)},y:{z.get("y", 0)},opacity:0,scale:.6,transformOrigin:"50% 50%"}},{{keyframes:[{{opacity:1,scale:1,duration:{(D or 1.1) * .3}}},{{x:0,y:0,duration:{(D or 1.1) * .7},ease:"power2.inOut"}}]}},{tt:.3f});' + (f'tl.to("{q}",{{scale:0,opacity:0,duration:.18}},{tt + (D or 1.1):.3f});' if z.get("vanish") else ""))
            elif how in ("sway", "spin", "pulse", "float"):
                c = D or {"sway": 1.6, "spin": 9, "pulse": .9, "float": 1.9}[how]; am = z.get("by", {"sway": 2.2, "spin": 360, "pulse": 1.06, "float": 9}[how]); rep = max(1, math.ceil(end / c)); f, g_ = {"sway": (f"rotation:{-am}", f"rotation:{am}"), "spin": ("rotation:0", f"rotation:{am}"), "pulse": ("scale:1", f"scale:{am}"), "float": ("y:0", f"y:{-am}")}[how]; org = o if how == "sway" or "origin" in z else "50% 50%"
                for j in range(rep): x0, x1 = (f, g_) if j % 2 == 0 or how == "spin" else (g_, f); js.append(f'tl.fromTo("{q}",{{{x0},transformOrigin:"{org}"}},{{{x1},duration:{c},ease:"{"none" if how == "spin" else "sine.inOut"}",immediateRender:{"true" if j == 0 else "false"}}},{tt + j * c:.3f});')
            else: sys.exit(f"unknown step '{how}'. Use one of: draw grow pop fade hide fall rise fly sway spin pulse float")
for i, a in enumerate(E.get("art", [])): art(a, i)
KIND = dict(flow=flow, checklist=checklist, compare=compare, counter=counter, cycle=cycle, title=title, label=label)
for i, g in enumerate(E.get("graphics", [])):
    if g["type"] not in KIND: sys.exit(f"unknown graphic '{g['type']}'. Use one of: {', '.join(KIND)}")
    a, b = when(g["at"]), when(g.get("until", "end")); h, w = KIND[g["type"]](g, i, a, b); clip(f"g{i}", a, b, h if w is None else f'<div class="box" style="{place(g.get("side", "right"), w)}">{h}</div>', "gfx")

# ---------- subtitles: short groups, the spoken word lights up
if E.get("captions", True):
    groups, cur = [], []
    for k, w in enumerate(S["words"]):
        cur.append(k); gap = S["words"][k + 1]["s"] - w["e"] if k + 1 < len(S["words"]) else 9
        if re.search(r"[.!?]$", w["w"]) or gap > .35 or len(cur) >= (4 if tall else 7) or (len(cur) >= 3 and w["w"].endswith(",")): groups.append(cur); cur = []
    if cur: groups.append(cur)
    for n, g in enumerate(groups):
        a = S["words"][g[0]]["s"] + lead - .06; nx = S["words"][groups[n + 1][0]]["s"] + lead - .06 if n + 1 < len(groups) else dur; b = min(nx, S["words"][g[-1]]["e"] + lead + .55); a = max(.05, a)
        clip(f"s{n}", a, b, '<div class="sub"><p id="s%d-p">%s</p></div>' % (n, " ".join(f'<span id="w{k}">{esc(S["words"][k]["w"])}</span>' for k in g)), "subs", 3); tw(f"#s{n}-p", {"opacity": 0, "y": 14 * u}, {"opacity": 1, "y": 0}, a, .14, "power2.out")
        for k in g: x = S["words"][k]; js.append(f'tl.set("#w{k}",{{color:"{C["marigold"]}"}},{x["s"] + lead:.3f});tl.set("#w{k}",{{color:"{C["cream"]}"}},{max(x["s"] + .08, min(x["e"], b - lead - .02)) + lead:.3f});')

# ---------- leaf wipe
def wipe(n, t):
    L = "M0 0C-60-40-60-150 0-230C60-150 60-40 0 0Z"; h = ""
    for k, (col, lag, wd) in enumerate((("leafLight", -.05, 1.0), ("leaf", 0, 1.12), ("leafDeep", .03, 1.0))):
        w = W * wd + 300 * u; m = 9 if tall else 6; e = "".join(f'<path d="{L}" transform="translate({x:.0f} {H * (j + .5) / m:.0f}) rotate({r + (12 if j % 2 else -10)}) scale({1.25 * u * (1.5 if tall else 1.35):.2f})"/>' for j in range(m) for x, r in ((40 * u, -90), (w - 40 * u, 90)))
        h += f'<svg id="x{n}{k}" class="wipe" width="{w:.0f}" height="{H}" viewBox="0 0 {w:.0f} {H}" fill="{C[col]}"><rect x="{30 * u:.0f}" width="{w - 60 * u:.0f}" height="{H}"/>{e}</svg>'; c = (W - w) / 2; d = W + 420 * u; js.append(f'tl.fromTo("#x{n}{k}",{{x:{c - d - 120 * u:.0f}}},{{x:{c:.0f},duration:.27,ease:"power1.out"}},{t - .28 + lag:.3f});tl.to("#x{n}{k}",{{x:{c + d + 120 * u:.0f},duration:.27,ease:"power1.in"}},{t + .01 + lag:.3f});')
    a = max(0, t - .5); body.append(f'<div id="x{n}" class="clip wipes" data-start="{a:.3f}" data-duration="{t + .6 - a:.3f}" data-track-index="2" data-layout-allow-overflow data-layout-allow-occlusion>{h}</div>')
for n, (t, k) in enumerate(P["cuts"]):
    if k == "leaves": wipe(n, t)
(ep / f"pings-{fmt}.json").write_text(json.dumps(sorted(pings)))

F = T["font"]; px = lambda v: f"{v * u:.1f}px"; M = ep / f"motion-{fmt}"; shutil.rmtree(M, ignore_errors=True); (M / "assets").mkdir(parents=True); shutil.copy(ep / f"host-{fmt}.mp4", M / "assets/host.mp4")
(M / "index.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width={W}, height={H}"><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{C["forest"]}}}#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:{F["display"]};color:{C["forest"]}}}#host{{position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover}}
.gfx,.subs,.wipes{{position:absolute;inset:0;overflow:visible}}.in{{position:absolute;inset:0}}.gfx{{z-index:5}}.arts{{position:absolute;inset:0;overflow:visible;z-index:4}}.pin{{position:absolute;left:0;top:0;width:0;height:0;transform-origin:0 0}}.cut{{position:absolute;transform-origin:50% 100%;filter:drop-shadow(0 {px(7)} {px(9)} rgba(8,20,18,.30))}}.cut svg{{width:100%;height:100%;overflow:visible;display:block}}.floor{{position:absolute;left:0;border-radius:50%;background:rgba(6,16,12,.50);filter:blur({px(13)})}}.subs{{z-index:6}}.wipes{{z-index:7}}.wipe{{position:absolute;top:0;left:0;overflow:visible}}.box{{position:absolute;display:flex}}
.flow{{display:flex;align-items:flex-start;justify-content:center;gap:{px(10)}}}.node{{display:flex;flex-direction:column;align-items:center;gap:{px(16)};width:{px(202)}}}.disc{{width:{px(184)};height:{px(184)};border-radius:50%;background:#FFFDF7;display:flex;align-items:center;justify-content:center;box-shadow:0 {px(10)} {px(30)} rgba(14,59,58,.20)}}.disc .ic{{width:56%;height:56%}}.node b{{font-size:{px(40)};font-weight:700}}.join{{font-size:{px(66)};font-weight:700;line-height:{px(184)};color:{C["forest"]}}}
.card{{background:#FFFDF7;border-radius:{px(36)};padding:{px(40)} {px(48)};box-shadow:0 {px(12)} {px(40)} rgba(14,59,58,.22)}}h3{{font-size:{px(46)};font-weight:800;margin-bottom:{px(14)}}}.row{{display:flex;align-items:center;gap:{px(24)};font-size:{px(42)};font-weight:600;padding:{px(12)} 0}}.row .ic{{width:{px(58)};height:{px(58)};flex:none}}.cmp{{display:flex;gap:{px(32)}}}.cmp .card{{width:{px(450)};text-align:center}}.cmp .ic{{width:{px(120)};height:{px(120)};margin-bottom:{px(14)}}}.card p{{font-size:{px(36)};font-weight:500;line-height:1.35}}.num{{text-align:center}}.num div{{font-size:{px(150)};font-weight:800;letter-spacing:-.03em;line-height:1.05;font-variant-numeric:tabular-nums;color:{C["teal"]}}}
.cyc{{position:relative}}.cyc>svg{{position:absolute;inset:0;width:100%;height:100%}}.cy{{position:absolute;margin:{px(-122)} 0 0 {px(-101)}}}.ttl{{text-align:center}}.ttl h1{{font-size:{px(128)};font-weight:800;letter-spacing:-.03em;line-height:1.02;text-wrap:balance}}.ttl p{{font-size:{px(48)};font-weight:600;margin-top:{px(16)}}}
.lab{{position:absolute;left:0;top:0;width:0;height:0}}.pill{{position:absolute;transform-origin:50% 100%;bottom:0;left:{px(-400)};right:{px(-400)};margin:auto;width:fit-content;white-space:nowrap;background:#FFFDF7;border-radius:{px(60)};padding:{px(16)} {px(38)};font-size:{px(40)};font-weight:700;box-shadow:0 {px(8)} {px(26)} rgba(14,59,58,.22)}}.pill i{{position:absolute;left:50%;bottom:{px(-11)};width:{px(26)};height:{px(26)};margin-left:{px(-13)};background:#FFFDF7;transform:rotate(45deg);border-radius:{px(4)}}}
.sub{{position:absolute;left:0;right:0;bottom:{px(300) if tall else px(38)};display:flex;justify-content:center}}.sub p{{max-width:82%;text-align:center;background:rgba(14,43,43,.84);color:{C["cream"]};font-size:{px(52) if tall else px(44)};font-weight:600;line-height:1.25;padding:{px(12)} {px(34)} {px(14)};border-radius:{px(26)}}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}"><video id="host" class="clip" src="assets/host.mp4" muted playsinline data-start="0" data-duration="{dur}" data-track-index="0"></video>
{chr(10).join(body)}</div><script>const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;</script></body></html>''')
print(f"2D layer ready: {len(E.get('graphics', []))} graphics, {sum(k == 'leaves' for _, k in P['cuts'])} wipes")
