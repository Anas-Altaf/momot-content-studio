"""Where does the voice breathe? A person breathes where a sentence or a part of it ends. A voice model sometimes stops after one small word, as if its breath got stuck.
usage: breath.py <folder>            looks at voice.wav and speech.json, takes the stops out of the sentences, rewrites both
       breath.py <folder> --check    only says where the voice stops inside a sentence
       breath.py <folder> --pause "hose." 0.5 ["days.#2" 0.4 ...]     adds silence after a word of a finished recording, so that a picture can speak
A stop inside a sentence shrinks to the length of a closed mouth. A stop at a comma or a full stop keeps its length, up to a limit."""
import json, pathlib, sys
import numpy as np, soundfile as sf
END, PART = "۔؟!.?", "،,:;؛"
INSIDE, LEAST = .055, .11                       # what stays of a stop inside a sentence; shorter ones are only consonants
def silences(x, sr, least=LEAST):
    n = int(sr * .02); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same")); q = e < np.percentile(e, 95) * .02; d = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); return [(a / sr, b / sr) for a, b in zip(d[::2], d[1::2]) if b - a >= least * sr]
def places(sil, W):
    """For each silence: the word it follows. A silence one word beside an end of sentence that has none belongs to that end: there the word times were wrong, not the voice."""
    P = [max([i for i, w in enumerate(W) if w["s"] < (a + b) / 2 - .01], default=-1) for a, b in sil]; mark = lambda i: 0 <= i < len(W) and W[i]["w"][-1] in END + PART
    for n, (a, b) in enumerate(sil):
        if b - a >= .2 and 0 <= P[n] < len(W) - 1 and not mark(P[n]):
            for k in (P[n] - 1, P[n] + 1):
                if mark(k) and W[k]["w"][-1] in END and k not in P and min(abs(W[k]["e"] - a), abs(W[k]["e"] - b)) < .45: P[n] = k; break
    return P
def smooth(x, sr, W):
    sil = silences(x, sr); P = places(sil, W); W = [dict(w) for w in W]; keep = []; gone = []; at = 0
    for (a, b), i in zip(sil, P):
        if 0 <= i < len(W) - 1:                 # the words beside a silence end and start where the sound does
            if W[i]["e"] > a or W[i]["e"] < a - .3: W[i]["e"] = max(a, W[i]["s"] + .05)
            if W[i + 1]["s"] < b: W[i + 1]["s"] = b; W[i + 1]["e"] = max(W[i + 1]["e"], b + .08)
        if i < 0 or i >= len(W) - 1 or W[i]["w"][-1] in END + PART: continue
        cut = (b - a) - INSIDE; m = a + INSIDE / 2; keep.append((at, m)); at = m + cut; gone.append((m, cut, W[i]["w"], W[i + 1]["w"]))
    keep.append((at, len(x) / sr)); out = np.zeros(0); f = int(.006 * sr)
    for a, b in keep:
        p = x[int(a * sr):int(b * sr)].copy()
        if len(out) and len(p) > f: r = np.linspace(0, 1, f); out[-f:] = out[-f:] * (1 - r) + p[:f] * r; p = p[f:]
        out = np.concatenate([out, p])
    new = lambda t: t - sum(min(max(0, t - m), c) + (.006 if t > m + c else 0) for m, c, *_ in gone)
    for w in W: w["s"], w["e"] = round(new(w["s"]), 3), round(new(w["e"]), 3)
    return out, W, gone
def stops(x, sr, W, least=.16):
    sil = silences(x, sr, least); return [(a, b - a, W[i]["w"], W[i + 1]["w"]) for (a, b), i in zip(sil, places(sil, W)) if 0 <= i < len(W) - 1 and W[i]["w"][-1] not in END + PART]
if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]); x, sr = sf.read(d / "voice.wav"); x = x if x.ndim == 1 else x.mean(1); S = json.loads((d / "speech.json").read_text())
    if "--pause" in sys.argv:
        a = sys.argv[sys.argv.index("--pause") + 1:]; W = S["words"]
        for w, sec in zip(a[::2], map(float, a[1::2])):
            w, _, n = w.partition("#"); hit = [i for i, q in enumerate(W) if q["w"] == w]; i = hit[int(n or 1) - 1] if len(hit) >= int(n or 1) else sys.exit(f"'{w}' is said {len(hit)} times. Write it with its full stop, as in the text")
            s0 = [q for q in silences(x, sr, .03) if W[i]["s"] < (q[0] + q[1]) / 2 < (W[i + 1]["e"] if i + 1 < len(W) else 1e9)]; m = min(((p + q) / 2 for p, q in s0), key=lambda t: abs(t - W[i]["e"]), default=W[i]["e"]); k = int(m * sr); x = np.concatenate([x[:k], np.zeros(int(sec * sr)), x[k:]])
            for q in W[i + 1:]: q["s"], q["e"] = round(q["s"] + sec, 3), round(q["e"] + sec, 3)
            print(f"{sec} s after {W[i]['w']}")
        sf.write(d / "voice.wav", x, sr); S["duration"] = round(len(x) / sr, 3); (d / "speech.json").write_text(json.dumps(S, ensure_ascii=False, indent=1)); sys.exit()
    if "--check" in sys.argv:
        for a, n, p, q in stops(x, sr, S["words"]): print(f"  {a:6.2f} s  {n:.2f} s between {p} and {q}")
        sys.exit()
    y, W, gone = smooth(x, sr, S["words"]); sf.write(d / "voice.wav", y, sr); S.update(words=W, duration=round(len(y) / sr, 3)); (d / "speech.json").write_text(json.dumps(S, ensure_ascii=False, indent=1))
    print(f"{len(gone)} stops taken out of sentences, {sum(g[1] for g in gone):.1f} s: " + "  ".join(f"{p}|{q}" for *_, p, q in gone))
