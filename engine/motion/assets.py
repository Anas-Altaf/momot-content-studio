"""The things a film shows, chosen and made before its scenes are drawn.
usage: assets.py <episode_dir>            makes what assets.json lists and draws them all on one sheet, assets.jpg, to be looked at
       assets.py <episode_dir> --again bank   makes "bank" anew, after its model or its paths were changed
assets.json: [{"name": "cuffs", "col": "red", "says": "the suspect is caught", "scene": "arr"}, ...]
  name   an icon of icons.js, a model of forge.py, or a drawing of this film: then give its "parts", in the grammar of icons.js
  col    the colour it has in the film, by its name in the kit, or #RRGGBB. "says": the one thing it must tell without words. If you cannot write that line, the film does not need the thing"""
import json, pathlib, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[2]; ep = pathlib.Path(sys.argv[1]).resolve(); E = json.loads((ep / "episode.json").read_text()); KIT = ROOT / "themes" / E["theme"] / "subthemes" / E["subtheme"]; again = set(sys.argv[3:]) if "--again" in sys.argv else set()
L = json.loads((ep / "assets.json").read_text()); C = dict(re.findall(r'(\w+): "(#[0-9A-Fa-f]{6})"', re.search(r"L\.color = {([^}]*)}", (KIT / "look.js").read_text())[1]))
icons = json.loads(subprocess.run(["node", "-e", 'global.S={};global.window=global;global.Path2D=class{constructor(d){this.d=d}};eval(require("fs").readFileSync(process.argv[1],"utf8"));console.log(JSON.stringify(Object.fromEntries(Object.entries(S.ICON).map(([k,v])=>[k,v.map(p=>[p.q,p.d,p.w])]))))', str(KIT.parent / "icons.js")], capture_output=True, text=True, check=True).stdout)
models = set(re.findall(r'"(\w+)": \w+', re.search(r"MODELS = {([^}]*)}", (ROOT / "engine/motion/forge.py").read_text())[1])); jobs, rows, bad = {}, [], []
for a in L:
    if not a.get("says"): bad.append(f"{a['name']}: write what it says"); continue
    col = C.get(a["col"], a["col"]).upper(); own = "parts" in a; d = (ep if own else KIT) / "objects"; key = f"{a['name']}-{col[1:]}"; parts = a.get("parts") or icons.get(a["name"])
    if not parts and a["name"] not in models: bad.append(f"{a['name']}: neither an icon nor a model. Give its parts here, add it to icons.js, or model it in forge.py"); continue
    have = json.loads((d / "index.json").read_text()) if (d / "index.json").exists() else {}; rows.append((a, d / f"{key}.webp"))
    if key not in have or a["name"] in again: jobs.setdefault(d, []).append({"name": a["name"], "col": col, "px": a.get("px", 640), "parts": parts or []})
if bad: sys.exit("assets.json\n  " + "\n  ".join(bad))
for d, J in jobs.items():
    print("making", ", ".join(j["name"] for j in J), flush=True); (ep / "_jobs.json").write_text(json.dumps(J)); r = subprocess.run([sys.executable, "-P", ROOT / "engine/motion/forge.py", ep / "_jobs.json", d], capture_output=True, text=True); (ep / "_jobs.json").unlink()
    if r.returncode: sys.exit(r.stderr[-900:])
n = min(6, len(rows)); W, H = 330, 420; im = Image.new("RGB", (n * W, -(-len(rows) // n) * H), (10, 10, 11)); dr = ImageDraw.Draw(im); big, small = ImageFont.load_default(24), ImageFont.load_default(17)
for i, (a, f) in enumerate(rows):
    x, y = i % n * W, i // n * H; o = Image.open(f).resize((W - 20, W - 20)); im.paste(o, (x + 10, y + 6), o); dr.text((x + 14, y + W - 4), a["name"], font=big, fill=(244, 244, 241)); t, line, yy = a["says"].split(), "", y + W + 26
    for w in t + [""]:
        if not w or dr.textlength(line + w, font=small) > W - 30: dr.text((x + 14, yy), line, font=small, fill=(150, 150, 160)); yy += 20; line = ""
        line += w + " "
im.save(ep / "assets.jpg", quality=92); print(f"{len(rows)} things on {ep / 'assets.jpg'}: look at every one before you draw a scene")
