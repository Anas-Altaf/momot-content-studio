"""Looks at a film once a second and reports the mistakes a machine can see. usage: review.py <episode_dir> <format>   (after build.py). Ends with 1 if something is found that episode.json does not accept."""
import json, pathlib, shutil, subprocess, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import soundfile as sf, breath
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]; ep, fmt = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]; E, S = (json.loads((ep / f).read_text()) for f in ("episode.json", "speech.json")); lead = E.get("lead", .5); dur = lead + S["duration"]
T = np.arange(.5, dur, 1.0); out = ep / "_review"; r = subprocess.run(["node", ROOT / "engine/motion/render.mjs", ep, fmt, "--audit", "--at", ",".join(f"{t:.1f}" for t in T), "--out", out, "--scale", ".15", "--workers", "4"], capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr[-500:])
F = [np.asarray(Image.open(f).convert("RGB"), np.float32).max(2) for f in sorted(out.glob("*.png"))]; A = json.loads((out / "text.json").read_text()); small, place = A["text"], A["place"]; shutil.rmtree(out); H, W = F[0].shape; tall = H > W
top, floor, sub = (.07, .755, .80) if tall else (.05, .86, .905); found = []
if place["top"] is not None: top, floor, sub = max(.02, place["top"] - .01), place["floor"], place["sub"]          # the look says where its stage is, whatever the shape
def runs(flags, least, what):
    i = 0
    while i < len(flags):
        j = i
        while j < len(flags) and flags[j]: j += 1
        if j - i >= least: found.append((float(T[i]), float(T[j - 1]), what))
        i = max(j, i + 1)
stage = [f[int(H * top):int(H * floor)] for f in F]; ground = np.median(np.stack([s[:, :max(2, W // 40)] for s in stage]), axis=(0, 2))[:, None]; lit = [(s - ground) > 34 for s in stage]; h = lit[0].shape[0]
def half(m): a, b = m[:h // 2].mean(), m[h // 2:].mean(); return min(a, b) < .010 and max(a, b) > .004
words = [m.any(1) for m in lit]; middle = [m[int(h * .30):int(h * .70)].mean() > .03 and (lambda y: abs(y.mean() / h - .5) < .13)(np.where(w)[0]) if w.any() else False for m, w in zip(lit, words)]          # one thing in the middle is not an empty half
runs([half(m) and not c for m, c in zip(lit, middle)], 3, "half of the stage is empty"); runs([m.mean() < .002 for m in lit], 2, "the stage is black")
runs([False] + [np.abs(a - b).mean() < .35 for a, b in zip(stage, stage[1:])], 4, "the picture stands still")
runs([(f[int(H * sub):int(H * (sub + .06))] > 120).mean() > .004 for f in F], 2, "something stands where the subtitles go")
for t, s, px, kind in small: found.append((t, t, f"too small to read: \"{s}\" is {px:.0f} px" if kind == "small" else f"words run into each other: \"{s}\""))
n = len(S["words"]); fast = {"en": 162, "ur": 185}.get(E.get("language", "en"), 165); wpm = n / S["duration"] * 60
if wpm > fast: found.append((0, dur, f"speech is too fast: {wpm:.0f} words a minute, {fast} at most"))
v, sr = sf.read(ep / "voice.wav")
for a, n, p, q in breath.stops(v if v.ndim == 1 else v.mean(1), sr, S["words"]): found.append((round(lead + a, 1), round(lead + a, 1), f"the voice stops {n:.2f} s inside a sentence, between \"{p}\" and \"{q}\": python engine/breath.py <folder of the recording>"))
ok = E.get("accept", []); left = [q for q in sorted(found) if not any(q[0] - 1 <= a["at"] <= q[1] + 1 and a.get("why") for a in ok)]
for a, b, w in left: print(f"  {a:6.1f} s{'' if a == b else f' to {b:.1f} s'}  {w}")
print(f"review: {len(left)} to fix" if left else f"review: nothing a machine can see ({wpm:.0f} words a minute). Now look at it yourself: docs/LESSONS.md"); sys.exit(1 if left else 0)
