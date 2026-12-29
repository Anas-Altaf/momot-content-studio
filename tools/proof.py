"""A contact sheet of chosen moments exactly as the viewer will see them: characters, art, labels and subtitles together.
usage: proof.py <episode_dir> <seconds,seconds,...> [format]     saves <episode>/proof-<format>.jpg"""
import json, os, pathlib, shutil, subprocess, sys
import cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]; ep = pathlib.Path(sys.argv[1]).resolve(); T = sorted(float(x) for x in sys.argv[2].split(",")); F = sys.argv[3] if len(sys.argv) > 3 else "landscape"; run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k); py = sys.executable
halves = [T[0::2], T[1::2]] if len(T) > 3 and os.cpu_count() >= 4 else [T]; jobs = []; shots = {}
for i, h in enumerate(halves):                                       # two at a time: each worker gets its own copy of the episode
    d = ep.parent / f".proof-{ep.name}-{i}"; shutil.rmtree(d, ignore_errors=True); d.mkdir(); [((d / f).symlink_to(ep / f)) for f in ("episode.json", "speech.json", "voice.wav")]
    if (ep / "art").exists(): (d / "art").symlink_to(ep / "art")
    jobs.append((d, h, subprocess.Popen([py, str(ROOT / "engine/stage.py"), str(d), F, "--check", ",".join(map(str, h)), "--scale", ".36", "--samples", "5"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
for d, h, p in jobs:
    out = p.communicate()[0]
    if p.returncode: print(out[-1500:]); sys.exit(1)
    for t, f in zip(h, sorted(d.glob(f"check-{F}-*.png"))): shots[t] = cv2.imread(str(f))
    shutil.rmtree(d)
run(py, ROOT / "engine/stage.py", ep, F, "--plan", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); E = json.loads((ep / "episode.json").read_text()); W, H = json.loads((ROOT / "themes" / E["theme"] / "theme.json").read_text())["formats"][F]["size"]; dur = json.loads((ep / f"plan-{F}.json").read_text())["dur"]; host = ep / f"host-{F}.mp4"; keep = ep / f"_host-{F}.mp4"; host.exists() and host.rename(keep)
ed = [0] + [(a + b) / 2 for a, b in zip(T, T[1:])] + [dur + .1]; lst = ep / "_p.txt"; txt = ""
for i, t in enumerate(T): f = ep / f"_p{i}.png"; cv2.imwrite(str(f), cv2.resize(shots[t], (W, H), interpolation=cv2.INTER_CUBIC)); txt += f"file '{f}'\nduration {ed[i + 1] - ed[i]:.4f}\n"
lst.write_text(txt + f"file '{f}'\n"); run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=24", "-c:v", "libx264", "-crf", "16", "-g", "12", "-pix_fmt", "yuv420p", host)
run(py, ROOT / "engine/graphics.py", ep, F, stdout=subprocess.DEVNULL); hf = ROOT / ".studio/node/node_modules/.bin/hyperframes"; out = ep / "_snap"; run(hf, "snapshot", ep / f"motion-{F}", "--at", ",".join(map(str, T)), "--no-end", "--output", out, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "DO_NOT_TRACK": "1", "HYPERFRAMES_NO_TELEMETRY": "1"})
fs = sorted((f for f in out.glob("*.png") if "sheet" not in f.name), key=lambda f: f.name); c = 4 if W > H else 6; w = 2560 // c; im = [cv2.resize(cv2.imread(str(f)), (w, round(w * H / W)), interpolation=cv2.INTER_AREA) for f in fs]
for t, x in zip(T, im): cv2.putText(x, f"{t:.1f}", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 3, cv2.LINE_AA); cv2.putText(x, f"{t:.1f}", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (20, 20, 20), 1, cv2.LINE_AA)
im += [np.zeros_like(im[0])] * (-len(im) % c); cv2.imwrite(str(ep / f"proof-{F}.jpg"), np.vstack([np.hstack(im[i:i + c]) for i in range(0, len(im), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); [f.unlink() for f in ep.glob("_p*")]; shutil.rmtree(out); host.unlink(); keep.exists() and keep.rename(host); print(ep / f"proof-{F}.jpg")
