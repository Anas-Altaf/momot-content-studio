"""Canopy music bed, synthesised from scratch (no samples, no licences). usage: music.py <seconds> <out.wav> [--pops t,t] [--end t] [--seed n]
Warm marimba over a soft pad in C pentatonic. --end places the four-note sign-off."""
import argparse, json, pathlib
import numpy as np, soundfile as sf
P = argparse.ArgumentParser(); P.add_argument("sec", type=float); P.add_argument("out"); P.add_argument("--pops", default=""); P.add_argument("--end", type=float); P.add_argument("--seed", type=int, default=1); A = P.parse_args()
bpm = json.loads((pathlib.Path(__file__).parents[1] / "theme.json").read_text())["audio"]["bpm"]
SR = 48000; D = A.sec; n = int(SR * D); buf = np.zeros((n + SR * 6, 2)); rng = np.random.default_rng(A.seed); b = 60 / bpm; end = A.end if A.end is not None else D - 1.2
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(t, s, g, pan=0):
    i = int(t * SR); s = s[:len(buf) - i]; buf[i:i + len(s), 0] += s * g * np.sqrt((1 - pan) / 2); buf[i:i + len(s), 1] += s * g * np.sqrt((1 + pan) / 2)
def mar(m, d=1.0):
    t = np.arange(int(SR * d)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 16) + .08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)) * np.minimum(1, t / .002)
def pad(m, d):
    t = np.arange(int(SR * d)) / SR; e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .7)
    return sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in (.997, 1.003, 2.001)) * e
def shaker():
    x = rng.normal(size=int(SR * .06)); x = np.diff(x, prepend=0); return x * np.exp(-np.arange(len(x)) / SR * 70)
def pop():
    t = np.arange(int(SR * .09)) / SR; return np.sin(2 * np.pi * np.cumsum(np.linspace(420, 1100, len(t))) / SR) * np.exp(-t * 38)
CH = [(48, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72]), (43, [62, 67, 69, 74])]; FIG = [[0, 2, 1, 3, 2, 1, 3, 2], [0, 1, 2, 3, 1, 2, 3, 1], [3, 1, 2, 0, 2, 3, 1, 2]]
t0 = k = 0
while t0 < end:
    root, ns = CH[k % 4]; fig = FIG[rng.integers(3)] if k % 4 else FIG[0]; d = min(4 * b + .5, max(.8, end + 1 - t0))
    for x in [root] + ns[:3]: add(t0, pad(x, d), .017)
    for i, p in enumerate(fig):
        t = t0 + i * b / 2
        if t < end - .1: add(t, mar(ns[p] + 12), .18 if i % 4 == 0 else .12, (-1) ** i * .35); add(t, shaker(), .010 if i % 2 else .005, .2)
    for j, m in ((0, root), (2, root + 7)):
        if t0 + j * b < end - .1: add(t0 + j * b, mar(m, 1.4), .28)
    k += 1; t0 = k * 4 * b
for i, m in enumerate([72, 76, 79, 84]): add(end + i * .08, mar(m, 1.8), .2, -.3 + .2 * i)
add(end, mar(48, 1.8), .3)
for t in [float(x) for x in A.pops.split(",") if x]: add(t, pop(), .16)
x = buf[:n]; f = int(min(.5, D / 4) * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(A.out, x / abs(x).max() * .7, SR)
