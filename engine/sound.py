"""Music, ambience and sound effects, all synthesised here: no samples and no licences.
usage: sound.py <episode_dir> <format>     writes music.wav and sfx.wav from plan-<format>.json"""
import json, pathlib, sys, zlib
import numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parents[1]; ep, fmt = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]; E, S, P = (json.loads((ep / f).read_text()) for f in ("episode.json", "speech.json", f"plan-{fmt}.json")); T = json.loads((ROOT / "themes" / E["theme"] / "theme.json").read_text())
SR = 48000; D = P["dur"]; n = int(SR * D); rng = np.random.default_rng(zlib.crc32(ep.name.encode())); tt = lambda d: np.arange(int(SR * d)) / SR
class Bus:
    def __init__(self): self.b = np.zeros((n + SR * 8, 2))
    def add(self, t, s, g=1.0, pan=0.0):
        i = max(0, int(t * SR)); s = s[:len(self.b) - i]; self.b[i:i + len(s), 0] += s * g * np.sqrt((1 - pan) / 2); self.b[i:i + len(s), 1] += s * g * np.sqrt((1 + pan) / 2)
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))
def env(x, a, r): t = np.arange(len(x)) / SR; d = len(x) / SR; return x * np.minimum(1, t / a) * np.minimum(1, (d - t) / r).clip(0)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- music
M = Bus(); b = 60 / T["audio"]["bpm"]; end = P["lead"] + S["duration"] + .12
def mar(m, d=1.0): t, f = tt(d), hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 16) + .08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)) * np.minimum(1, t / .002)
def pad(m, d): t = tt(d); return sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in (.997, 1.003, 2.001)) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .7).clip(0)
def pluck(m, d=.8): t, f = tt(d), hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 2.5 * k)) / k for k in (1, 2, 3, 4)) * np.minimum(1, t / .003)
def shaker(): x = np.diff(rng.normal(size=int(SR * .06)), prepend=0); return x * np.exp(-np.arange(len(x)) / SR * 70)
PROG = [[(48, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72]), (43, [62, 67, 69, 74])], [(41, [60, 65, 69, 72]), (43, [62, 67, 69, 74]), (45, [60, 64, 69, 72]), (48, [60, 64, 67, 72])]]; FIG = [[0, 2, 1, 3, 2, 1, 3, 2], [0, 1, 2, 3, 1, 2, 3, 1], [3, 1, 2, 0, 2, 3, 1, 2], [0, 2, 3, 2, 1, 3, 2, 1]]
t0 = k = 0
while t0 < end:
    root, ns = PROG[(k // 4) % 2][k % 4]; fig = FIG[rng.integers(4)] if k % 4 else FIG[0]; d = min(4 * b + .5, max(.8, end + 1 - t0)); full = k >= 2
    for x in [root] + ns[:3]: M.add(t0, pad(x, d), .017)
    for i, p in enumerate(fig):
        t = t0 + i * b / 2
        if t < end - .1: M.add(t, mar(ns[p] + 12), .17 if i % 4 == 0 else .11, (-1) ** i * .35); M.add(t, shaker(), (.010 if i % 2 else .005) * (1 if full else .4), .2)
    for j, m in ((0, root), (2, root + 7), (3, root + 12)):
        if t0 + j * b < end - .1 and (j < 3 or full): M.add(t0 + j * b, mar(m, 1.4), .27 if j < 3 else .14)
    if full and k % 2 == 0:
        for j, m in ((1.5, ns[2]), (2.5, ns[3]), (3, ns[1] + 12)):
            if t0 + j * b < end - .1: M.add(t0 + j * b, pluck(m + 12), .05, -.4)
    k += 1; t0 = k * 4 * b
for i, m in enumerate([72, 76, 79, 84]): M.add(end + i * .08, mar(m, 1.8), .2, -.3 + .2 * i)
M.add(end, mar(48, 1.8), .3)

# ---------- places
X = Bus()
def wind(d, g): x = band(rng.normal(size=int(SR * d)), 90, 520); t = np.arange(len(x)) / SR; return x / (abs(x).max() + 1e-9) * g * (.7 + .3 * np.sin(t * .9 + rng.uniform(0, 6)))
def chirp():
    f0 = rng.uniform(2600, 4200); out = []
    for _ in range(rng.integers(2, 5)): d = rng.uniform(.05, .11); t = tt(d); f = f0 * (1 + rng.uniform(-.16, .22) * t / d + .035 * np.sin(2 * np.pi * 34 * t)); out += [np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.5, np.zeros(int(SR * rng.uniform(.02, .07)))]
    return np.concatenate(out)
def cricket(): t = tt(.17); return np.sin(2 * np.pi * 4350 * t) * np.clip(np.sin(2 * np.pi * 26 * t), 0, 1) * np.sin(np.pi * t / .17)
for a, e, s in P["sets"]:
    s = {"outdoor": "meadow", "indoor": "workshop", "night": "evening"}.get(P.get("sounds", {}).get(s, ""), s); d = e - a + .3; a = max(0, a - .15)
    if s in ("grove", "meadow"):
        X.add(a, env(wind(d, .022 if s == "grove" else .030), .25, .25)); t = a + rng.uniform(.1, .6)
        while t < e - .4: X.add(t, chirp(), rng.uniform(.012, .028), rng.uniform(-.8, .8)); t += rng.uniform(.6, 1.9)
    elif s == "night":
        X.add(a, env(wind(d, .012), .25, .25)); t = a
        while t < e - .2: X.add(t, cricket(), .013, -.6); X.add(t + .31, cricket(), .008, .6); t += .78
        t = a
        while t < e: c = band(rng.normal(size=int(SR * .02)), 900, 6000) * np.exp(-np.arange(int(SR * .02)) / SR * 260); X.add(t, c / (abs(c).max() + 1e-9), rng.uniform(.006, .035), .45); t += rng.exponential(.11)
    elif s == "evening":
        X.add(a, env(wind(d, .014), .25, .25)); t = a
        while t < e - .2: X.add(t, cricket(), .008, -.5); t += .92
    elif s == "workshop": X.add(a, env(wind(d, .007), .2, .2))

# ---------- effects
def pop(p=1.0): t = tt(.09); return np.sin(2 * np.pi * np.cumsum(np.linspace(420 * p, 1100 * p, len(t))) / SR) * np.exp(-t * 38)
def whoosh(d=.75): x = rng.normal(size=int(SR * d)); q = len(x) // 6; o = np.concatenate([band(x[i * q:(i + 1) * q], f, f * 2.4) for i, f in enumerate((350, 700, 1300, 1500, 900, 450))]); t = np.arange(len(o)) / len(o); return o / abs(o).max() * np.sin(np.pi * t) ** 1.6
def step(): t = tt(.10); x = band(rng.normal(size=len(t)), 120, 1500); return np.sin(2 * np.pi * 85 * t) * np.exp(-t * 60) * .8 + x / abs(x).max() * np.exp(-t * 75) * .5
def flap(): t = tt(.13); x = band(rng.normal(size=len(t)), 150, 900); return x / abs(x).max() * np.sin(np.pi * t / .13) ** 2
def bell(m): t, f = tt(.7), hz(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)) * np.exp(-t * 7) * np.minimum(1, t / .002)
for t in P["pops"]: X.add(t + .05, pop(), .10)
for t, k in P["cuts"]:
    if k == "leaves": X.add(t - .40, whoosh(), .075)
for i, t in enumerate(P["steps"]): X.add(t, step(), .060, (-1) ** i * .15)
for t in P["hops"]: X.add(t, pop(.7), .06); X.add(t + .45, step(), .10)
for a, e in P["wings"]:
    t = a
    while t < e: X.add(t, flap(), .085); t += .2
f = ep / f"pings-{fmt}.json"
for i, t in enumerate(json.loads(f.read_text()) if f.exists() else []): X.add(t, bell([84, 86, 88, 91, 93, 96][i % 6]), .035, -.2 + .1 * (i % 5))

for bus, name, peak in ((M, "music", .7), (X, "sfx", None)):
    x = bus.b[:n]; q = int(min(.5, D / 4) * SR); x[-q:] *= np.linspace(1, 0, q)[:, None]; sf.write(ep / f"{name}.wav", x / abs(x).max() * peak if peak else np.clip(x, -1, 1), SR)
print("sound ready")
