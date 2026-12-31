"""Which music fits this film, and is it clean enough to stand under a voice? Nothing here knows a topic: a film says what it wants, the library is measured, the best come first.
usage: music.py add <file> --title ... --by ... --licence ... --source ...    measures a track and puts it into assets/music/library.json
       music.py for <episode_dir> [--clip out.mp4]                            ranks the library for this film; --clip lets a person hear the first three under the film's own voice
episode.json: "music": {"want": {"pace": 84, "feel": "dark", "drive": 0.5}, "track": {...}, "energy": [...]}
  pace   beats a minute that suit how the story is told    feel   "dark" or "bright"    drive   0 calm to 1 pushing
A track with hiss, crackle or distortion is left out, however well it fits: under a voice it is only noise."""
import argparse, json, pathlib, re, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
ROOT = pathlib.Path(__file__).resolve().parents[1]; LIB = ROOT / "assets/music/library.json"; SR = 22050; HISS, ROUGH = -42.0, .03          # the most of both that stays unheard under a voice
def sound(f, sr=SR, ss=0, t=None): r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), *(["-t", str(t)] if t else []), "-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32)
def measure(f):
    x = sound(f, t=200); n, h = 2048, 512; M = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n).astype(np.float32); S = np.abs(np.fft.rfft(M, axis=1)); fr = np.fft.rfftfreq(n, 1 / SR); on = np.maximum(0, np.diff(np.log1p(20 * S), axis=0)).sum(1); on -= np.convolve(on, np.ones(21) / 21, "same"); fps = SR / h
    a = np.correlate(on, on, "full")[len(on) - 1:]; bp = np.arange(66, 150, .5); sc = np.array([sum(np.interp(60 / b * fps * k, np.arange(len(a)), a) for k in (1, 2, 4, 8)) for b in bp]); bpm = float(bp[sc.argmax()]); beat = float(sc.max() / a[0] / 4)
    P = (S ** 2).mean(0); band = lambda lo, hi: P[(fr >= lo) & (fr < hi)].sum() + 1e-12; mid = (fr > 3500) & (fr < 10000); L = np.log(S[:, mid] ** 2 + 1e-12); rough = float(np.median(np.exp(L.mean(1)) / ((S[:, mid] ** 2).mean(1) + 1e-12)))
    N = 1 << 16; k = max(1, len(x) // N); Q = np.abs(np.fft.rfft(x[:k * N].reshape(-1, N) * np.hanning(N), axis=1)).mean(0); fq = np.fft.rfftfreq(N, 1 / SR); m = (fq > 250) & (fq < 2500); ch = np.zeros(12); np.add.at(ch, np.round(69 + 12 * np.log2(fq[m] / 440)).astype(int) % 12, Q[m] ** 2)
    c = [max(np.corrcoef(np.roll(q, j), ch)[0, 1] for j in range(12)) for q in ([6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17], [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])]
    quiet = np.percentile(S[:, mid].mean(1), 10); loud = S[:, (fr > 200) & (fr < 3500)].mean()          # what is still there in the high range when nothing plays there: hiss
    return dict(bpm=bpm, beat=round(beat, 2), dark=round(float((c[0] - c[1]) / 2 + .5), 2), low=round(float(band(20, 200) / P.sum()), 2), hiss=round(float(20 * np.log10(quiet / loud + 1e-9)), 1), rough=round(rough, 3), seconds=round(len(x) / SR))
clean = lambda m: m["hiss"] <= HISS and m["rough"] <= ROUGH
def rank(want):
    """The clean tracks of the library, the best for this film first."""
    out = []
    for q in json.loads(LIB.read_text()) if LIB.exists() else []:
        m = q["measured"]
        if not clean(m): continue
        pace = min(abs(np.log2(m["bpm"] * k / want.get("pace", 85))) for k in (.5, 1, 2)); feel = abs(m["dark"] - {"dark": .62, "bright": .40}.get(want.get("feel"), .5)) / .2 if want.get("feel") else 0; drive = min(1, m["low"] * .6 + max(0, m["bpm"] - 60) / 120); out.append((round(float(1.6 * pace + .5 * feel + .8 * abs(drive - want.get("drive", .5)) + .4 * (1 - m["beat"])), 3), q))
    return sorted(out, key=lambda r: r[0])
def best(want):
    R = rank(want)
    if not R: sys.exit("the library has no clean track. Add one: engine/music.py add <file>")
    q = R[0][1]; return {"file": q["file"], "bpm": q["measured"]["bpm"], "title": q["title"]}
# ---------- how loud may it be?
SPEAK, GAPS = 22.0, -13.0          # the voice stands this far above the music while somebody speaks; in the gaps the music stays this far below the voice
VOICE = "[0:a]aresample=48000,adelay={lead},highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:makeup=2,pan=stereo|c0=c0|c1=c0"; DUCK = "sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300"
def heard(ep, vol, lead):
    """Voice against music as an ear on a phone gets them: (while speaking, in the gaps), in dB."""
    run = lambda fc: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", ep / "voice.wav", "-i", ep / "music.wav", "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-ar", "24000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); V = VOICE.format(lead=round(lead * 1000)); v = run(V + "[o]"); m = run(V + f",asplit[v][k];[v]anullsink;[1:a]volume={vol}[m];[m][k]{DUCK}[o]")
    K = butter(2, [150, 9000], "band", fs=24000, output="sos"); n = min(len(v), len(m)); v, m = sosfilt(K, v[:n]), sosfilt(K, m[:n]); on = np.zeros(n, bool); db = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12)
    for w in json.loads((ep / "speech.json").read_text())["words"]: on[int((w["s"] + lead) * 24000):int((w["e"] + lead) * 24000)] = True
    act = ~on & (np.convolve(np.abs(m), np.ones(2400) / 2400, "same") > 1e-5); return db(v[on]) - db(m[on]), (db(m[act]) if act.any() else -99) - db(v[on])
def level(ep, lead, most=.42):
    """The volume at which the music carries the film and never fights the voice. Loudness is measured, never guessed."""
    vol = most
    for _ in range(5):
        a, b = heard(ep, vol, lead); over = max(SPEAK - a, b - GAPS)
        if over <= .2: break
        vol *= 10 ** (-(over + .1) / 20)
    else: sys.exit(f"the music stays too loud: {a:.1f} dB under the voice")
    print(f"music at {vol:.2f}: voice {a:.0f} dB above it while speaking, {-b:.0f} dB in the gaps", file=sys.stderr); return vol
def clip(ep, R, out):
    """The first three under this film's voice, numbered, for a person to choose by ear."""
    D = pathlib.Path(out).parent; v = ep / "voice.wav"; L = []
    for i, (_, q) in enumerate(R[:3]): f = D / f"_c{i}.wav"; L.append(f); subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "15.5", "-i", v, "-ss", "8", "-t", "17", "-i", ROOT / q["file"], "-filter_complex", VOICE.format(lead=600) + f",apad=whole_dur=17,asplit[v][k];[1:a]aresample=48000,loudnorm=I=-20,volume=0.30[m];[m][k]{DUCK}[d];[v][d]amix=inputs=2:normalize=0,afade=t=out:st=16:d=1[a]", "-map", "[a]", "-t", "17", f], check=True)
    n = len(L); subprocess.run(["ffmpeg", "-v", "error", "-y", *sum([["-i", f] for f in L], []), "-f", "lavfi", "-i", f"color=c=0x0A0A0B:s=720x720:r=10:d={17 * n}", "-filter_complex", "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a];[{n}:v]" + ",".join(f"drawtext=font=Sans:fontcolor=white:fontsize=280:x=(w-tw)/2:y=(h-th)/2:text={i + 1}:enable='between(t,{17 * i},{17 * i + 16.99})'" for i in range(n)) + "[v]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True); [f.unlink() for f in L]
if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "measure":
        for f in a: print(pathlib.Path(f).stem, json.dumps(measure(f)))
    elif c == "add":
        P = argparse.ArgumentParser(); P.add_argument("file"); [P.add_argument(f"--{k}", required=True) for k in ("title", "by", "licence", "source")]; o = P.parse_args(a); m = measure(o.file)
        if not clean(m): sys.exit(f"{o.title}: not clean enough to stand under a voice (hiss {m['hiss']} dB, {HISS} at most; roughness {m['rough']}, {ROUGH} at most). Not added")
        f = ROOT / "assets/music" / (re.sub(r"[^a-z0-9]+", "-", o.title.lower()).strip("-") + ".mp3"); f.parent.mkdir(parents=True, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", o.file, "-map", "0:a", "-map_metadata", "-1", "-b:a", "160k", f], check=True); B = [q for q in (json.loads(LIB.read_text()) if LIB.exists() else []) if q["title"] != o.title]; B.append(dict(title=o.title, file=str(f.relative_to(ROOT)), by=o.by, licence=o.licence, source=o.source, measured=m)); LIB.write_text(json.dumps(B, indent=1, ensure_ascii=False) + "\n"); print("added", o.title, m)
    elif c == "level": E = json.loads((pathlib.Path(a[0]) / "episode.json").read_text()); print(f"{level(pathlib.Path(a[0]), E.get('lead', .5)):.4f}")
    elif c == "for":
        ep = pathlib.Path(a[0]); w = (json.loads((ep / "episode.json").read_text()).get("music") or {}).get("want", {}); R = rank(w); print("wanted:", w or "nothing said: put \"want\" into \"music\" of episode.json")
        for i, (z, q) in enumerate(R): print(f"  {i + 1}. {q['title']}   distance {z}   {q['measured']['bpm']:.0f} beats a minute, dark {q['measured']['dark']}")
        if "--clip" in a: clip(ep, R, a[a.index("--clip") + 1])
