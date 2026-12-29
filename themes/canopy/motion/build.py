"""2D layer: kinetic captions, the branch graphic. usage: build.py <episode_dir> <format>
Needs speech.json and <episode>/host-<format>.mp4. Writes a HyperFrames project to <episode>/motion-<format>/."""
import html, json, pathlib, shutil, sys
H = pathlib.Path(__file__).resolve().parents[1]; T = json.loads((H / "theme.json").read_text()); C = T["color"]; M = T["motion"]
ep, fmt = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]; E = json.loads((ep / "episode.json").read_text()); S = json.loads((ep / "speech.json").read_text())
lead = E.get("lead", .35); dur = round(lead + S["duration"] + E.get("tail", .9), 3); W, Ht = T["formats"][fmt]["size"]; words = S["words"]; wide = W > Ht
small, big, top = {"landscape": (56, 112, 0), "vertical": (58, 118, 170), "square": (42, 84, 50), "portrait": (48, 96, 80)}[fmt]
gw = {"landscape": "100%", "vertical": "100%", "square": "620px", "portrait": "740px"}[fmt]
box = "left:110px;top:0;width:780px;height:1080px;justify-content:center;" if wide else f"left:90px;top:{top}px;width:{W - 180}px;align-items:center;text-align:center;"
caps = [c.replace("|", " | ").split() for c in E["captions"]]
assert sum(len([w for w in c if w != "|"]) for c in caps) == len(words), "captions must use every script word, in order"
body = js = ""; i = 0
starts = []; n = 0
for c in caps: starts.append(words[n]["s"] + lead); n += len([w for w in c if w != "|"])
for g, c in enumerate(caps):
    st = round(max(.05, starts[g] - .1), 3); en = dur if g == len(caps) - 1 else round(starts[g + 1] - .12, 3); lines = [[]]; two = "|" in c
    for w in c: lines.append([]) if w == "|" else lines[-1].append(w)
    h = ""
    for k, line in enumerate(lines):
        h += f'<div class="{"big" if k or not two else "small"}">'
        for w in line:
            assert w == words[i]["w"], f"caption word {w!r} should be {words[i]['w']!r}"
            h += f'<span class="w" id="w{i}">{html.escape(w)}</span> '
            js += f'tl.fromTo("#w{i}",{{y:44,opacity:0,rotation:3}},{{y:0,opacity:1,rotation:0,duration:{M["wordIn"]},ease:"{M["easeIn"]}"}},{max(st, words[i]["s"] + lead - .08):.3f});\n'; i += 1
        h += "</div>"
    G = E.get("graphic")
    if G and g == len(caps) - 1 and G["type"] == "branch":
        t = next(w["s"] for w in words if w["w"].strip(".,!?").lower() == G["word"].lower()) + lead; pts = [(150, 118), (400, 88), (650, 112)]
        h += '<svg id="branch" viewBox="0 0 800 250"><path id="bough" d="M10 170 C120 100 240 130 380 112 S620 140 790 96"/>'
        for k, ((x, y), lab) in enumerate(zip(pts, G["labels"])):
            up = f"M0 0 C-34 -26 -34 -66 0 -92 C34 -66 34 -26 0 0 Z"
            h += f'<g transform="translate({x} {y})"><g id="lf{k}"><path class="lf" d="{up}"/><path class="vein" d="M0 -6 V-70"/></g><text id="lb{k}" y="82">{html.escape(lab)}</text></g>'
            js += f'tl.fromTo("#lf{k}",{{scale:0,rotation:-40,transformOrigin:"50% 100%"}},{{scale:1,rotation:{(-14, 6, 16)[k]},duration:.45,ease:"back.out(2.2)"}},{t + .3 + k * .28:.3f});tl.fromTo("#lb{k}",{{opacity:0}},{{opacity:1,duration:.2}},{t + .42 + k * .28:.3f});\n'
        h += "</svg>"; js += f'const bo=document.querySelector("#bough"),bl=bo.getTotalLength();bo.style.strokeDasharray=bl;tl.fromTo(bo,{{strokeDashoffset:bl,opacity:0}},{{strokeDashoffset:0,duration:.8,ease:"power2.out"}},{t:.3f});tl.set(bo,{{opacity:1}},{t + .01:.3f});\n'
    body += f'<div id="c{g}" class="clip cap" data-start="{st}" data-duration="{round(en - st, 3)}" data-track-index="{2 + g % 2}"><div id="i{g}">{h}</div></div>\n'
    if g < len(caps) - 1: js += f'tl.to("#i{g}",{{opacity:0,y:-28,duration:{M["wordOut"]},ease:"{M["easeOut"]}"}},{en - M["wordOut"] - .01:.3f});\n'
P = ep / f"motion-{fmt}"; (P / "assets").mkdir(parents=True, exist_ok=True); shutil.copy(ep / f"host-{fmt}.mp4", P / "assets/host.mp4")
(P / "index.html").write_text(f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width={W}, height={Ht}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{Ht}px;overflow:hidden;background:#{C["sand"]}}}
#root{{position:relative;width:{W}px;height:{Ht}px;font-family:{T["font"]["display"]}}}#host{{position:absolute;inset:0;width:{W}px;height:{Ht}px;object-fit:cover}}
.cap{{position:absolute;display:flex;flex-direction:column;{box}}}.w{{display:inline-block}}
.small{{font-size:{small}px;font-weight:600;color:#0B5F63;line-height:1.15}}.big{{font-size:{big}px;font-weight:{T["font"]["displayWeight"]};color:#{C["forest"]};line-height:1.0;letter-spacing:-.03em;margin-top:8px;text-wrap:balance}}
#branch{{display:block;width:{gw};margin:30px auto 0;overflow:visible}}#bough{{fill:none;stroke:#{C["bark"]};stroke-width:14;stroke-linecap:round}}.lf{{fill:#{C["leaf"]}}}.vein{{stroke:#{C["leafLight"]};stroke-width:5;stroke-linecap:round}}
text{{font:700 38px {T["font"]["display"]};fill:#{C["forest"]};text-anchor:middle}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{Ht}">
<video id="host" class="clip" src="assets/host.mp4" muted playsinline data-start="0" data-duration="{dur}" data-track-index="0"></video>
{body}</div><script>const tl=gsap.timeline({{paused:true}});
{js}window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;</script></body></html>''')
print(f"motion layer ready: {dur}s, {len(caps)} captions")
