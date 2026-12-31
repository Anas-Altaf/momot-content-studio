"""One film, any pair of languages. A pair is <spoken>-<screen>: en-en, ur-en, ur-ur, en-ur.
usage: pair.py <episode_dir> <pair>            puts the pair together and prints its folder
       pair.py <episode_dir> <spoken> voice    prepares the folder in which that language is recorded, and prints it
The film is written once, in English. langs/<language>.json in the episode holds everything another language needs:
  text, say, pauses   the script in that language, see docs/LANGUAGES.md
  marks               which word of this script stands for each moment the film names, the same names as in episode.json: {"plug": "نکال", "worse": "پھر#2"}
  screen              the words on the screen: {"Your move": "اب آپ"}
  captions            {"en": [...]} the script's sentences in another language, one for one, for a pair whose screen is not in the spoken language"""
import json, pathlib, re, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; ep = pathlib.Path(sys.argv[1]).resolve(); pair = sys.argv[2]; read = lambda f: json.loads(f.read_text()); E = read(ep / "episode.json"); stop = sys.exit
spoken, _, screen = pair.partition("-"); screen = screen or spoken
for q in {spoken, screen}:
    if not (ROOT / f"languages/{q}.json").exists(): stop(f"no language '{q}'. Ready: {', '.join(sorted(f.stem for f in (ROOT / 'languages').glob('*.json')))}")
    if q != "en" and not (ep / f"langs/{q}.json").exists(): stop(f"this film has no {ep.name}/langs/{q}.json yet")
look = ROOT / "themes" / E["theme"] / "subthemes" / E.get("subtheme", "-") / "look.json"
if look.exists() and read(look).get("real") and len(sys.argv) < 4:          # whoever the script names is shown as they really look, or a reason is written down
    sys.path.insert(0, str(ROOT / "engine/motion")); import real
    if bad := real.check(ep): stop("real things\n  " + "\n  ".join(bad))
own = lambda q: {} if q == "en" else read(ep / f"langs/{q}.json"); V, W = own(spoken), own(screen); P = read(ROOT / f"languages/{spoken}.json"); marks = V.get("marks", {}) if spoken != "en" else E.get("marks", {})
if spoken != "en":
    E.update({k: V[k] for k in ("text", "say", "title") if k in V}, pauses=V.get("pauses", []), narrator=V.get("narrator", P["narrator"]), voice={**P["voice"], **V.get("voice", {})})
E.update(language=spoken, screen=screen, marks=marks); home = ep / "langs" / spoken
if len(sys.argv) > 3:
    home.mkdir(parents=True, exist_ok=True); (home / "episode.json").write_text(json.dumps(E, ensure_ascii=False, indent=1)); print(home); sys.exit()
src = ep if spoken == "en" else home
if not (src / "speech.json").exists(): stop(f"This film has no voice in '{spoken}' yet. Record it: ./studio voice {ep.name} {spoken}")
film = (ep / "film.html").read_text(); used = set(re.findall(r'\btr\("((?:[^"\\]|\\.)*)"', film))
if screen != "en":
    if miss := sorted(used - set(W["screen"])): stop(f"langs/{screen}.json: screen has no words for {miss}")
    E["words"] = W["screen"]
if miss := sorted(set(read(ep / "episode.json").get("marks", {})) - set(marks)): stop(f"langs/{spoken}.json: marks has no {miss}")
S = read(src / "speech.json")
if spoken != screen:                                          # captions: each sentence keeps its time, its words share it by length
    cut, cap = [[]], V["captions"][screen] if spoken != "en" else W["captions"][spoken]
    for w in S["words"]:
        cut[-1].append(w)
        if re.search(r"[.!?۔؟]$", w["w"]): cut.append([])
    cut = [q for q in cut if q]; E["captions"] = []
    if len(cut) != len(cap): stop(f"{len(cut)} sentences are spoken, {len(cap)} captions are written: they must match one to one")
    for q, line in zip(cut, cap):
        t, e = q[0]["s"], q[-1]["e"]; ws = line.split(); one = (e - t) / sum(len(w) + 2 for w in ws)
        for w in ws: d = one * (len(w) + 2); E["captions"].append({"w": w, "s": round(t, 3), "e": round(t + d, 3)}); t += d
out = ep / "langs" / f"{ep.name}-{pair}"; out.mkdir(parents=True, exist_ok=True); (out / "episode.json").write_text(json.dumps(E, ensure_ascii=False, indent=1))
if (ep / "assets.json").exists(): shutil.copy(ep / "assets.json", out / "assets.json")
for f, d in (("film.html", ep), ("speech.json", src), ("voice.wav", src)): shutil.copy(d / f, out / f)
for d in ("assets", "objects", "real"):
    if (ep / d).exists(): shutil.copytree(ep / d, out / d, dirs_exist_ok=True)
print(out)
