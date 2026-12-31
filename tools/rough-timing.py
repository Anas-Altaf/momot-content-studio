"""Guess when each word will be spoken, to build and look at a film before its voice is recorded. usage: rough-timing.py <episode_dir>
Copies the episode to work/<name> with a guessed speech.json; look at it with tools/look.sh work/<name> ... Copy film.html there again after each change."""
import json, pathlib, re, shutil, sys
ep = pathlib.Path(sys.argv[1]).resolve(); E = json.loads((ep / "episode.json").read_text()); d = pathlib.Path(__file__).resolve().parents[1] / "work" / ep.name; d.mkdir(parents=True, exist_ok=True); t = 0; W = []; seen = {}; P = {}
for r, s in E.get("pauses", []): a, _, n = r.partition("#"); P[a, int(n or 1)] = s
for w in E["text"].split():
    n = .10 + .042 * len(re.sub(r"\W", "", w)); W.append({"w": w, "s": round(t, 3), "e": round(t + n, 3)}); seen[w] = seen.get(w, 0) + 1; t += n + .02 + (.26 if w[-1] in ".?!" else .12 if w[-1] == "," else 0) + P.get((w, seen[w]), 0)
bad = [k for k in P if seen.get(k[0], 0) < k[1]]; bad and sys.exit(f"pauses on words that are not there: {bad}")
json.dump({"duration": round(t, 3), "words": W, "mouth": []}, open(d / "speech.json", "w")); shutil.copy(ep / "episode.json", d); [shutil.copy(f, d) for f in ep.glob("film.html")]; print(f"{t:.0f} seconds, in {d}")
