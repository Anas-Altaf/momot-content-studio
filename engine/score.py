"""Music and sound effects for films without characters, played here from nothing: no samples, no licences.
The film composes; this file only holds the instruments. usage: score.py <episode_dir> <format>     writes music.wav and sfx.wav

episode.json:  "music": {"bpm": 92, "chords": ["Dm9", "Bbmaj7", "Fmaj7", "C6"], "bars": 1, "room": 0.3, "swing": 0,
                         "energy": [[0, 0.3], ["viral", 0.6], ["stops", 0]],
                         "layers": [{"play": "pad", "level": 0.5}, {"play": "keys", "steps": "x..x..x.", "notes": "arp", "octave": 5, "from": 0.4}]}
  energy   how full the music is over time, 0 to 1, tied to words. A layer sounds once energy reaches its "from". 0 is silence.
  steps    x plays, X plays louder, . rests; the line repeats. One step is a sixteenth, or set "div": 8, 12, 32.
  notes    root, fifth, chord, arp, arpdown, wander, top, or a list of chord steps like [0, 2, 4, 1]
The film's own cues (S.cue in film.html) become effects: see SFX below."""
import json, pathlib, re, sys, zlib
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
ROOT = pathlib.Path(__file__).resolve().parents[1]; ep, fmt = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]; E, SP, Q = (json.loads((ep / f).read_text()) for f in ("episode.json", "speech.json", f"cues-{fmt}.json"))
SR = 48000; D = Q["dur"]; N = int(SR * D); LEAD = E.get("lead", .5); rng = np.random.default_rng(zlib.crc32(ep.name.encode())); tt = lambda d: np.arange(int(SR * d)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
norm = lambda w: re.sub(r"[^\w\u064b-\u0652']|_", "", w.lower())
def when(x):
    if isinstance(x, (int, float)): return float(x)
    m = re.fullmatch(r"(.+?)(?:#(\d+))?([+-][\d.]+)?", x); w, n, d = m[1], int(m[2] or 1), float(m[3] or 0)
    if w == "end": return D + d
    if (k := w + (f"#{m[2]}" if m[2] else "")) in E.get("marks", {}): w, _, n = E["marks"][k].partition("#"); n = int(n or 1); m = re.fullmatch(r"(.+?)(?:#(\d+))?([+-][\d.]+)?", E["marks"][k] + (m[3] or ""))
    hit = [q for q in SP["words"] if norm(q["w"]) == norm(w)]; same = [q for q in hit if q["w"].strip(".,!?;:'\"") == w]; q = same[0] if same and not m[2] else hit[n - 1] if len(hit) >= n else sys.exit(f"'{x}' is not in the script"); return q["s"] + LEAD + d - .06
class Bus:
    def __init__(self): self.b = np.zeros((N + SR * 6, 2))
    def add(self, t, s, g=1.0, pan=0.0):
        i = int(t * SR); s = np.asarray(s)
        if i < 0: s = s[-i:]; i = 0
        s = s[:max(0, len(self.b) - i)]
        if s.ndim == 1: self.b[i:i + len(s), 0] += s * g * np.cos((pan + 1) * np.pi / 4) * 1.2; self.b[i:i + len(s), 1] += s * g * np.sin((pan + 1) * np.pi / 4) * 1.2
        else: self.b[i:i + len(s)] += s * g
def filt(x, kind, f, order=2): return sosfilt(butter(order, np.clip(np.atleast_1d(f) / (SR / 2), 1e-4, .98) if np.ndim(f) else min(.98, f / (SR / 2)), kind, output="sos"), x, axis=0)
def noise(d): return rng.normal(size=int(SR * d))
def ad(t, a, k): return np.minimum(1, t / a) * np.exp(-t * k)
def edges(x, a=.01, r=.05): x = np.array(x); n, m = min(int(a * SR), len(x)), min(int(r * SR), len(x)); s = (slice(None),) + (None,) * (x.ndim - 1); x[:n] *= np.linspace(0, 1, n)[s]; x[-m:] *= np.linspace(1, 0, m)[s]; return x
_v = {}
def verb(seconds):
    """A room: noise that dies away, darker as it goes."""
    k = round(seconds, 1)
    if k not in _v: t = tt(k * 1.4); r = rng.normal(size=(len(t), 2)) * np.exp(-t * 6.9 / k)[:, None]; r = filt(r, "low", 5200, 1); r = filt(r, "high", 220, 1); r[:int(.012 * SR)] = 0; _v[k] = r / np.sqrt((r ** 2).sum(0))
    return _v[k]
def room(x, seconds, wet): return x if wet <= 0 else x * (1 - wet * .4) + np.stack([fftconvolve(x[:, c], verb(seconds)[:, c])[:len(x)] for c in (0, 1)], 1) * wet

# ---------- instruments: each returns one note
def pad(f, d, v): t = tt(d + 1.2); x = np.stack([sum(((f * k * t + p) % 1 * 2 - 1) for k, p in zip((.994, 1.0, 1.007), rng.random(3))) for _ in (0, 1)], 1) / 3; e = np.minimum(1, t / .7) * np.minimum(1, np.maximum(0, d + 1.2 - t) / 1.2); return filt(x, "low", min(2600, f * 4 + 300 * v), 2) * e[:, None] * .5
def strings(f, d, v): t = tt(d + .5); vib = 1 + .003 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .8); ph = np.cumsum(f * vib) / SR; x = np.stack([sum(((ph * k + p) % 1 * 2 - 1) for k, p in zip((.997, 1.003), rng.random(2))) for _ in (0, 1)], 1) / 2; return filt(x, "low", 2400 + 1500 * v, 1) * (np.minimum(1, t / .25) * np.minimum(1, np.maximum(0, d + .5 - t) / .5))[:, None] * .42
def keys(f, d, v): t = tt(min(3.2, d + 1.6)); m = np.sin(2 * np.pi * f * 14 * t) * .22 * np.exp(-t * 26) * v + np.sin(2 * np.pi * f * t) * (.55 + .5 * v) * np.exp(-t * 3); return np.sin(2 * np.pi * f * t + m) * ad(t, .003, 2.0) * np.minimum(1, (t[-1] - t) / .1) * .75
def pluck(f, d, v): n = int(SR / f); b = rng.uniform(-1, 1, n); b = np.convolve(b, [.5, .5], "same") if v < .8 else b; x = np.zeros(int(SR * min(2.4, d + 1.4))); x[:n] = b; a = np.zeros(n + 2); a[0] = 1; a[n] = -.498; a[n + 1] = -.498; return edges(lfilter([1], a, x), .001, .1) * .55
def marimba(f, d, v): t = tt(1.1); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5) + .28 * v * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 17) + .07 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 42)) * np.minimum(1, t / .002)
def bell(f, d, v): t = tt(2.6); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, .6, 1.8), (2.0, .3, 2.6), (2.76, .22, 4), (5.4, .10, 7))) * np.minimum(1, t / .002)
def synth(f, d, v): t = tt(min(.9, d + .25)); x = sum(((f * k * t) % 1 * 2 - 1) for k in (.996, 1.004)) / 2; q = filt(x, "low", min(9000, f * (2.5 + 6 * v)), 2); return q * ad(t, .003, 7) * .7
def bass(f, d, v): t = tt(d + .08); x = np.sin(2 * np.pi * f * t) + .30 * np.tanh(3 * np.sin(2 * np.pi * f * t + .4)) + .14 * v * np.sin(4 * np.pi * f * t); return edges(x * np.exp(-t * .9), .006, .07) * .62
def kick(f, d, v): t = tt(.42); return np.sin(2 * np.pi * np.cumsum(46 + 105 * np.exp(-t * 34)) / SR) * np.exp(-t * 9) + .10 * edges(filt(noise(.42), "high", 2500) * np.exp(-t * 260), .001, .01)
def snare(f, d, v): t = tt(.22); return filt(noise(.22), "band", (900, 7000), 1) * np.exp(-t * 21) * .5 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * .35
def clap(f, d, v): t = tt(.26); e = sum(np.where(t >= o, np.exp(-(t - o) * k), 0) for o, k in ((0, 180), (.011, 180), (.023, 24))); return filt(noise(.26), "band", (900, 5200), 1) * e * .42
def hat(f, d, v): t = tt(.07); return filt(noise(.07), "high", 7600) * np.exp(-t * 75) * .32
def openhat(f, d, v): t = tt(.3); return filt(noise(.3), "high", 7000) * np.exp(-t * 13) * .24
def shaker(f, d, v): t = tt(.09); return filt(noise(.09), "band", (4200, 11000), 1) * np.sin(np.pi * np.minimum(1, t / .09)) ** 2 * .3
def rim(f, d, v): t = tt(.06); return (np.sin(2 * np.pi * 1720 * t) + .5 * np.sin(2 * np.pi * 2480 * t)) * np.exp(-t * 95) * .4
def clock(f, d, v): t = tt(.05); return (np.sin(2 * np.pi * 2900 * t) + .7 * np.sin(2 * np.pi * 4300 * t)) * np.exp(-t * 170) * .5
PLAY = dict(pad=pad, strings=strings, keys=keys, pluck=pluck, marimba=marimba, bell=bell, synth=synth, bass=bass, kick=kick, snare=snare, clap=clap, hat=hat, openhat=openhat, shaker=shaker, rim=rim, clock=clock); LONG = {"pad", "strings"}; DRUM = {"kick", "snare", "clap", "hat", "openhat", "shaker", "rim", "clock"}

# ---------- chords by name
NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); KIND = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "9": (0, 4, 7, 10, 14), "maj9": (0, 4, 7, 11, 14), "m9": (0, 3, 7, 10, 14), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "add9": (0, 4, 7, 14), "madd9": (0, 3, 7, 14), "sus2": (0, 2, 7), "sus4": (0, 5, 7), "dim": (0, 3, 6), "m11": (0, 3, 7, 10, 17), "5": (0, 7, 12)}
def chord(s):
    s, _, low = s.partition("/"); m = re.fullmatch(r"([A-G])([#b]?)(.*)", s)
    if not m or m[3] not in KIND: sys.exit(f"unknown chord '{s}'. Kinds: {', '.join(KIND)}")
    r = NOTE[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]]; b = NOTE[low[0]] + {"#": 1, "b": -1}.get(low[1:2], 0) if low else r; return r % 12, [r % 12 + i for i in KIND[m[3]]], b % 12

LK = ROOT / "themes" / E["theme"] / "subthemes" / E.get("subtheme", "auto-subtheme") / "look.json"; MU = E.get("music") or {}; MU = {**json.loads(LK.read_text()).get("music", {}), **MU} if LK.exists() else MU          # a sub-theme brings its own band; the film brings the energy
M = Bus(); W = Bus()
import music as library
if (TR := MU.get("track") or ("want" in MU and library.best(MU["want"]))):
    """A recorded track in place of the played one: {"file": "assets/music/x.mp3", "from": 12, "bpm": 80}. The film's energy leads it: calm means far away and dull, full means close and open, 0 means silence. It comes back on a beat."""
    import subprocess; raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(TR.get("from", 0)), "-i", ROOT / TR["file"], "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float); beat = 60 / TR["bpm"]; bar = int(4 * beat * SR); f = int(.05 * SR)
    if len(x) < N: n = len(x) // bar * bar; y = x[:n]; y = np.concatenate([y] * (N // n + 2)); [y.__setitem__(slice(k * n - f, k * n), y[k * n - f:k * n] * np.linspace(1, .6, f)[:, None]) for k in range(1, N // n + 2)]; x = y          # goes round on a whole bar
    ks = sorted((when(a), b) for a, b in MU.get("energy", [[0, 1]])); K = [[k, v] for k, v in ks]; tm = np.arange(N) / SR; en = np.interp(tm, [k for k, _ in K], [v for _, v in K]); out = np.zeros((N, 2)); at = 0; pos = 0          # after a silence the track starts again on the first beat of a bar
    quiet = [(a, next((q[0] for q in K if q[0] > a and q[1] > .001), D)) for (z, v), (a, w) in zip(K, K[1:]) if v > .001 >= w]
    for a, b in quiet + [(D, D)]: i, j = int(at * SR), min(N, int(a * SR)); out[i:j] = x[pos:pos + j - i]; pos = min(len(x) - N, -(-(pos + j - i) // bar) * bar) if len(x) > N else 0; at = b
    out = filt(out, "high", 38, 1); out = out - .30 * filt(out, "band", (900, 3200), 1); out = filt(filt(out, "low", 5200, 1), "low", 8500, 1); far = filt(out, "low", 1100, 1); near = np.clip((en - .25) / .4, 0, 1)[:, None] ** .5          # a step back where the voice lives; nothing is ever boosted, a boost brings up noise
    x = far * (1 - near) + out * near; w = np.convolve(np.minimum(1, .45 + .55 * en) * (en > .001), np.ones(f) / f, "same"); x = x * w[:, None]
    x = x / (np.sqrt((x[w > .01] ** 2).mean()) + 1e-9) * .12; x = x * min(1, .95 / (abs(x).max() + 1e-9)); n = int(1.2 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; sf.write(ep / "music.wav", x, SR); MU = {**MU, "layers": [1]}          # only made even, never squeezed: how loud it is in the film is measured later, in engine/music.py
elif MU:
    beat = 60 / MU["bpm"]; bar = 4 * beat * MU.get("bars", 1); C = [chord(x) for x in MU["chords"]]; ks = sorted((when(a), b) for a, b in MU.get("energy", [[0, 1]])); energy = lambda t: float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks])); off = when(MU.get("start", 0)); duck = np.ones(N + SR * 6)
    for L in MU["layers"]:
        p = L["play"]; f = PLAY.get(p) or sys.exit(f"unknown instrument '{p}'. Use one of: {', '.join(PLAY)}"); lo, hi = L.get("from", 0), L.get("to", 9); g = L.get("level", .5); wet = L.get("wet", .1 if p in DRUM or p == "bass" else 1); pan = L.get("pan", 0); octv = L.get("octave", {"bass": 2, "pad": 4, "strings": 4}.get(p, 5)); a, b = when(L.get("start", 0)), when(L.get("stop", "end")); bus = Bus(); lvl = lambda t: 0 if (e := energy(t)) <= .001 or e < lo or e > hi or not a - .01 <= t < b else min(1, .35 + .65 * e)
        if p in LONG:
            i = 0
            while off + i * bar < D:
                t = off + i * bar; v = lvl(t + .05)
                if v: [bus.add(t, f(hz(12 * (octv + 1) + n - (12 if n > 11 else 0)), bar, v), g * v / len(C[i % len(C)][1]) * 1.6, 0) for n in C[i % len(C)][1]]
                i += 1
        else:
            st = L.get("steps", "x..." if p not in DRUM else "x...x..."); div = L.get("div", 16); step = 4 * beat / div; nt = L.get("notes", "root" if p == "bass" else "arp"); j = 0; hold = L.get("hold", 1.0)
            for i in range(int((D - off) / step)):
                t = off + i * step + (MU.get("swing", 0) * step if i % 2 else 0); s = st[i % len(st)]
                if s == ".": continue
                v = lvl(t); j += 1
                if not v: continue
                r, ns, low = C[int((i * step + 1e-6) / bar) % len(C)]; up = [n + 12 * o for o in (0, 1) for n in ns]; acc = 1.0 if s == "X" else .72
                pick = [low] if nt == "root" else [low + (7 if j % 2 else 0)] if nt == "fifth" else ns if nt == "chord" else [up[j % len(ns)]] if nt == "arp" else [up[::-1][j % (2 * len(ns))]] if nt == "arpdown" else [up[int(rng.integers(len(up)))]] if nt == "wander" else [max(ns)] if nt == "top" else [up[nt[j % len(nt)] % len(up)]]
                for n in pick: bus.add(t + (rng.normal() * .003 if p not in ("kick", "bass") else 0), f(hz(12 * (octv + 1) + n), step * hold, v * acc), g * v * acc * (.55 if len(pick) > 1 else 1) * rng.uniform(.9, 1.05), pan + (L.get("spread", 0) * (-1) ** j))
                if p == "kick": q = int(t * SR); n = int(.22 * SR); duck[q:q + n] = np.minimum(duck[q:q + n], 1 - MU.get("pump", .35) * v * (1 - np.linspace(0, 1, len(duck[q:q + n]))) ** 1.5)
        if p not in ("kick",): bus.b *= duck[:, None]
        M.b += bus.b; W.b += bus.b * wet
    amount = MU.get("room", .3); x = M.b + (room(W.b, MU.get("roomSize", 2.2), 1) - W.b * .6) * amount if amount else M.b
    en = np.interp(np.arange(len(x)) / SR, [k[0] for k in ks], [1.0 if k[1] > .001 else 0.0 for k in ks]); cut = np.ones(len(x))
    for (t0, a), (t1, b) in zip(ks, ks[1:]):                                   # a fall to zero is a real cut: the room goes quiet too
        if a > .001 >= b: i, j = int(t0 * SR), int(t1 * SR); cut[i:j] = np.linspace(1, 0, max(1, j - i)); n = next((int(k[0] * SR) for k in ks if k[0] >= t1 and k[1] > .001), len(x)); cut[j:n] = 0
    x = x * cut[:, None]; peak = np.percentile(abs(x[:N]), 99.9) + 1e-9; x = np.tanh(x / peak * .8) * .72; n = int(1.2 * SR); x = x[:N]; x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; sf.write(ep / "music.wav", x, SR)
else: sf.write(ep / "music.wav", np.zeros((N, 2)), SR)

# ---------- effects. Every one takes d (seconds), p (pitch, 1 is normal) and k (hardness, 0 to 1)
def sweep(a, b, d, e=1.0): t = tt(d); return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** ((t / d) ** e)) / SR)
def air(d, lo, hi, curve): x = noise(d); n = 24; q = len(x) // n; o = np.concatenate([filt(np.r_[x[max(0, i * q - 2000):i * q], x[i * q:(i + 1) * q]], "band", (lo + (hi - lo) * curve(i / n) * .6, lo + (hi - lo) * curve(i / n) + 500), 1)[-q:] for i in range(n)]); return filt(o, "low", 9000, 1)
def s_tick(d, p, k): t = tt(.03); return np.sin(2 * np.pi * 2300 * p * t) * np.exp(-t * 190) * .6
def s_click(d, p, k): t = tt(.05); return (filt(noise(.05), "band", (1500, 6000), 1) * np.exp(-t * 160) + np.sin(2 * np.pi * 420 * p * t) * np.exp(-t * 90)) * .7
def s_pop(d, p, k): return sweep(320 * p, 900 * p, .1) * ad(tt(.1), .002, 38)
def s_blip(d, p, k): t = tt(.09); return (np.sin(2 * np.pi * 980 * p * t) + .4 * np.sin(2 * np.pi * 1960 * p * t)) * ad(t, .002, 45) * .6
def s_whoosh(d, p, k): d = d or .7; x = air(d, 250 * p, 3200 * p, lambda u: np.sin(np.pi * u) ** 1.3); t = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * t) ** 1.8 * 1.5
def s_zoom(d, p, k): d = d or 1.4; x = air(d, 140 * p, 1900 * p, lambda u: u); t = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * t ** 1.5) ** 1.5 * 1.3 + sweep(55 * p, 130 * p, len(x) / SR)[:len(x)] * np.sin(np.pi * t) ** 2 * .35
def s_thud(d, p, k): t = tt(.5); return np.sin(2 * np.pi * np.cumsum(48 * p + 90 * np.exp(-t * 26)) / SR) * np.exp(-t * 8) + filt(noise(.5), "low", 900) * np.exp(-t * 40) * .5
def s_land(d, p, k): t = tt(.28); return np.sin(2 * np.pi * np.cumsum(90 * p + 80 * np.exp(-t * 40)) / SR) * np.exp(-t * 17) * .8
def s_riser(d, p, k): d = d or 2; t = tt(d); u = t / d; x = air(d, 200, 5200, lambda q: q ** 1.6); x = np.r_[x, np.zeros(len(t) - len(x))]; return (x * .9 + sum(((np.cumsum(70 * p * 2 ** (u * 2) * m) / SR) % 1 * 2 - 1) for m in (.995, 1.005)) * .10) * u ** 2.4
def s_drop(d, p, k): return edges(sweep(210 * p, 34, d or 1.3, .55), .003, .3) * np.linspace(1, .2, int(SR * (d or 1.3)))
def s_powerdown(d, p, k): d = d or 1.4; t = tt(d); ph = np.cumsum(260 * p * np.exp(-t * 2.4) + 18) / SR; return filt((ph % 1 * 2 - 1) + (ph * 1.507 % 1 * 2 - 1) * .5, "low", 1400) * np.exp(-t * 1.6) * .5
def s_powerup(d, p, k): d = d or .9; t = tt(d); u = t / d; ph = np.cumsum(60 * p + 230 * p * u ** 1.6) / SR; return edges(filt((ph % 1 * 2 - 1) + (ph * 1.5 % 1 * 2 - 1) * .5, "low", 1500) * np.sin(np.pi * u ** .8) * .5, .01, .15)
def s_alarm(d, p, k): d = d or 1; t = tt(d); return edges(np.tanh(2 * np.sin(2 * np.pi * 620 * p * t)) * (np.sin(2 * np.pi * 3.4 * t) > 0) * .28, .01, .08)
def s_ping(d, p, k): t = tt(1.1); return np.sin(2 * np.pi * 1320 * p * t) * ad(t, .003, 5) * .5
def s_chime(d, p, k): x = np.zeros(int(SR * 2.8)); [x.__setitem__(slice(int(i * .075 * SR), int(i * .075 * SR) + len(b)), x[int(i * .075 * SR):int(i * .075 * SR) + len(b)] + b * .5) for i, m in enumerate((72, 76, 79, 84)) for b in [bell(hz(m) * p, 1, .8)[:int(2.4 * SR)]]]; return x
def s_paper(d, p, k): d = d or .35; x = filt(noise(d), "band", (1800 * p, 8500), 1) * np.repeat(rng.uniform(.2, 1, int(d * 70) + 1), int(SR / 70) + 1)[:int(SR * d)]; return edges(x * .5, .02, d * .5)
def s_scribble(d, p, k): d = d or .8; t = tt(d); return edges(filt(noise(d), "band", (1400 * p, 5200), 1) * (.35 + .65 * np.abs(np.sin(2 * np.pi * (4.5 * t + .5 * np.sin(5 * t))))) * .42, .02, .08)
def s_pen(d, p, k):
    """A marker on a board: a tap, then the felt running, faster in the middle of the stroke, with a little squeak."""
    d = max(.08, d or .25); t = tt(d); u = t / d; run = np.sin(np.pi * np.minimum(1, u * 1.02)) ** .55; n = filt(noise(d), "band", (700 * p, 3600 * p), 1) * run * (.75 + .25 * np.sin(2 * np.pi * 37 * t + 3 * np.sin(9 * t))); q = np.sin(2 * np.pi * np.cumsum(1500 * p + 700 * p * run) / SR) * run ** 3 * .07 * (.4 + k); x = np.zeros(len(t) + int(.03 * SR)); x[:len(t)] += edges(n * .6 + q, .004, .03); b = s_click(0, .55 * p, k)[:len(x)] * .5; x[:len(b)] += b; return x
def s_type(d, p, k):
    d = d or .5; x = np.zeros(int(SR * (d + .1))); t = 0.0
    while t < d: c = s_tick(0, p * rng.uniform(.55, .75), k) * rng.uniform(.5, 1); i = int(t * SR); x[i:i + len(c)] += c; t += rng.uniform(.035, .06)
    return x
def s_flow(d, p, k):
    """Many small things going by. k is how many."""
    d = d or 3; x = np.zeros(int(SR * (d + .2))); u = 0.0
    while u < d: c = s_blip(0, p * rng.choice([.5, .6, .75, .9, 1.0, 1.2]), 0) * rng.uniform(.15, .6); i = int(u * SR); x[i:i + len(c)] += c; u += rng.exponential(1 / (6 + 60 * k))
    t = np.arange(len(x)) / SR; return x * np.minimum(1, t / .4) * np.minimum(1, np.maximum(0, d - t) / .5)
def s_hum(d, p, k): d = d or 3; t = tt(d); return edges(sum(np.sin(2 * np.pi * 58 * p * m * t) / m for m in (1, 2, 3, 5)) * .22 + filt(noise(d), "band", (200, 900), 1) * .05, min(.8, d * .3), min(.8, d * .3))
def s_heat(d, p, k): d = d or 3; t = tt(d); u = t / d; ph = np.cumsum(70 * p * 2 ** (u * 1.6)) / SR; return edges(filt(((ph % 1 * 2 - 1) + (ph * 1.01 % 1 * 2 - 1)) * (1 + .4 * np.sin(2 * np.pi * (4 + 9 * u) * t)), "low", 900) * u ** 1.6 * .34, .05, .03)
def s_water(d, p, k): x = np.zeros(int(SR * .7)); [x.__setitem__(slice(i := int(o * SR), i + len(c)), x[i:i + len(c)] + c * g) for o, f, g in ((0, 420, 1), (.09, 760, .5), (.17, 1050, .3)) for c in [sweep(f * p, f * 2.1 * p, .11) * ad(tt(.11), .004, 30)]]; return x
def s_tock(d, p, k): t = tt(.09); return (np.sin(2 * np.pi * 1450 * p * t) + .6 * np.sin(2 * np.pi * 2230 * p * t)) * np.exp(-t * 85) * .6
SFX = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
X = Bus(); R = Bus()
for q in Q["cues"]:
    f = SFX.get(q["kind"]) or sys.exit(f"unknown sound '{q['kind']}'. Use one of: {', '.join(SFX)}"); x = f(q.get("d", 0), q.get("p", 1), q.get("k", .5)); x = x / (abs(x).max() + 1e-9) * q.get("v", .3); X.add(q["t"], x, 1, q.get("pan", 0)); R.add(q["t"], x, q.get("wet", .35), q.get("pan", 0))
x = X.b + (room(R.b, E.get("fxRoom", 1.4), 1) - R.b * .6) * .5; n = int(.4 * SR); x = x[:N]; x[-n:] *= np.linspace(1, 0, n)[:, None]; sf.write(ep / "sfx.wav", np.tanh(x), SR); print(f"sound ready: {len(MU.get('layers', []))} layers, {len(Q['cues'])} effects")
