"""Puts a film together: your film.html, the word timings, fonts, libraries and the kit, in one page that can be drawn at any moment.
usage: build.py <episode_dir> <format>      writes motion-<format>/index.html

episode.json may ask for: "fonts": ["@fontsource-variable/anybody/standard.css"], "libs": ["d3-geo"], "data": {"land": "world-atlas/land-110m.json"}.
Fonts and libraries come from npm once and are then used offline. Only free licences: fonts from Fontsource are open source."""
import json, pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; NODE = ROOT / ".studio/node"; NM = NODE / "node_modules"; ep, fmt = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
E, S = json.loads((ep / "episode.json").read_text()), json.loads((ep / "speech.json").read_text()); T = json.loads((ROOT / "themes" / E["theme"] / "theme.json").read_text()); w, h = T["formats"][fmt]["size"]; SUB = E.get("subtheme", "auto-subtheme"); SUBS = ROOT / "themes" / E["theme"] / "subthemes"; LK = {}
if SUB != "auto-subtheme":                                      # a fixed look: its fonts, icons and parts come with it
    if not (SUBS / SUB / "look.json").exists(): sys.exit(f"no sub-theme '{SUB}'. Use one of: auto-subtheme, {', '.join(sorted(q.parent.name for q in SUBS.glob('*/look.json')))}")
    LK = json.loads((SUBS / SUB / "look.json").read_text()); [E.__setitem__(k, LK.get(k, []) + [x for x in E.get(k, []) if x not in LK.get(k, [])]) for k in ("fonts", "libs")]
out = w; stage = LK.get("stage", {}).get(fmt, {}); w, h = stage.get("size", (w, h))          # a look may draw a shape on a larger board of the same shape: then its things keep their sizes and the picture is taken smaller
LANG = E.get("language", "en"); SCR = E.get("screen", LANG); UR = SCR == "ur";          # what is spoken, and what is read
NQ = "@fontsource/gulzar"
lead = E.get("lead", .5); dur = round(lead + S["duration"] + E.get("tail", 1.5), 3)
def pkg(x): p = x.split("/"); return "/".join(p[:2]) if x[0] == "@" else p[0]
need = {"gsap"} | ({NQ} if UR else set()) | {pkg(x) for x in E.get("fonts", []) + E.get("libs", []) + list(E.get("data", {}).values())}; miss = [p for p in sorted(need) if not (NM / p).exists()]
if miss: print("getting", *miss); subprocess.run(["npm", "i", "--silent", "--no-audit", "--no-fund", *miss], cwd=NODE, check=True)
M = ep / f"motion-{fmt}"; shutil.rmtree(M, ignore_errors=True); (M / "lib").mkdir(parents=True); head = []
def script(src, name): shutil.copy(src, M / "lib" / name); head.append(f'<script src="lib/{name}"></script>')
for g in ("gsap", "MorphSVGPlugin", "DrawSVGPlugin", "MotionPathPlugin", "SplitText", "CustomEase"): script(NM / f"gsap/dist/{g}.min.js", f"{g}.js")
for x in E.get("libs", []):
    if "/" in x.split("@")[-1] and x.endswith(".js"): f = NM / x
    else: d = NM / x; J = json.loads((d / "package.json").read_text()); f = d / (J.get("jsdelivr") or J.get("unpkg") or J["main"])
    script(f, re.sub(r"\W", "-", x) + ".js")
for x in E.get("fonts", []):
    p, _, css = x.partition(pkg(x) + "/"); css = css or "index.css"; d = M / "fonts" / pkg(x).split("/")[-1]; d.mkdir(parents=True, exist_ok=True); src = (NM / pkg(x) / css).read_text(); keep = "\n".join(b for b in re.findall(r"(?:/\*.*?\*/\s*)?@font-face\s*{.*?}", src, re.S) if not re.search(r"cyrillic|greek|vietnamese|hebrew|arabic|devanagari|thai", b) or E.get("allScripts"))
    for u in set(re.findall(r"url\(\.?/?([^)]+?\.woff2)\)", keep)): (d / u).parent.mkdir(parents=True, exist_ok=True); shutil.copy(NM / pkg(x) / u, d / u)
    (d / pathlib.Path(css).name).write_text(keep); head.append(f'<link rel="stylesheet" href="fonts/{d.name}/{pathlib.Path(css).name}">')
if UR:                                                           # every font of the look gets the Urdu letters it lacks, so no kit and no film has to name another font
    f = next((NM / NQ / "files").glob("*-arabic-400-normal.woff2")); (M / "fonts").mkdir(exist_ok=True); shutil.copy(f, M / "fonts/urdu.woff2"); faces = set()
    for b in [b for q in (M / "fonts").glob("*/*.css") for b in re.findall(r"@font-face\s*{.*?}", q.read_text(), re.S)]:          # with the weights of the font itself, or the browser takes one of the two for everything
        d = dict(re.findall(r"(font-(?:family|weight|stretch|style)):\s*([^;}]+)", b)); faces.add(";".join(f"{k}:{v.strip()}" for k, v in sorted(d.items())))
    head.append("<style>" + "".join(f"@font-face{{{q};src:url(fonts/urdu.woff2) format('woff2');size-adjust:106%;unicode-range:U+0600-06FF,U+0750-077F,U+200C-200F,U+FB50-FDFF,U+FE70-FEFF}}" for q in sorted(faces)) + "</style>")
STORES = [SUBS / SUB / "objects", ep / "objects"]
def objects():
    """Solid things already made, for a kit whose finish is solid."""
    out = {}
    if E.get("finish", LK.get("finish")) != "solid": return out
    (M / "objects").mkdir(exist_ok=True)
    for d in STORES:
        for k, box in (json.loads((d / "index.json").read_text()) if (d / "index.json").exists() else {}).items(): shutil.copy(d / f"{k}.webp", M / "objects" / f"{k}.webp"); out[k] = box
    return out
if (ep / "real").exists(): shutil.copytree(ep / "real", M / "real")
data = {k: json.loads((NM / v if (NM / v).exists() else ep / v).read_text()) for k, v in E.get("data", {}).items()}; (M / "lib/data.js").write_text("window.DATA=" + json.dumps(data) + ";window.META=" + json.dumps(dict(view=E.get("view"), lang=SCR, tr=E.get("words", {}), marks=E.get("marks", {}), caps=E.get("captions"), finish=E.get("finish", LK.get("finish", "line")), objects=objects(), own={a["name"]: a["parts"] for a in (json.loads((ep / "assets.json").read_text()) if (ep / "assets.json").exists() else []) if a.get("parts")}, real=sorted(q.stem for q in (ep / "real").glob("*.webp")) if (ep / "real").exists() else [], w=w, h=h, px=out / w, tall=stage.get("tall", h > w), fps=T["motion"]["fps"], fmt=fmt, lead=lead, dur=dur, words=S["words"])) + ";"); head.append('<script src="lib/data.js"></script>'); script(ROOT / "engine/motion/kit.js", "kit.js")
body = ""
if LK: shutil.copy(SUBS / SUB / "look.css", M / "lib/look.css"); head.append('<link rel="stylesheet" href="lib/look.css">'); [shutil.copy(a, M / "lib" / b) for a, b in ((SUBS / "icons.js", "icons.js"), (SUBS / "base.js", "base.js"), (SUBS / SUB / "look.js", "look.js"))]; body = "".join(f'<script src="lib/{q}.js"></script>' for q in ("icons", "base", "look"))
if (ep / "assets").exists(): shutil.copytree(ep / "assets", M / "assets")
(M / "index.html").write_text(f'<!doctype html><html lang="{SCR}"><head><meta charset="utf-8">{"".join(head)}<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{w}px;height:{h}px;overflow:hidden;position:relative}}#subs{{position:absolute;inset:0;pointer-events:none}}#subs p{{position:absolute;visibility:hidden}}</style></head><body class="{fmt}">{body}{(ep / "film.html").read_text()}</body></html>')
if E.get("finish", LK.get("finish")) == "solid":          # a film shows only things that were chosen, made and looked at first
    q = subprocess.run(["node", ROOT / "engine/motion/render.mjs", ep, fmt, "--needs"], capture_output=True, text=True); miss = json.loads(q.stdout.strip().split("\n")[-1]) if q.returncode == 0 else sys.exit(q.stderr[-600:])
    if miss: sys.exit("not made yet: " + ", ".join(f"{j['name']} {j['col']}" for j in miss) + ". Add each to assets.json with what it says, run tools/assets.sh and look at the sheet")
print(f"film page ready: {dur}s, {w}x{h}")
