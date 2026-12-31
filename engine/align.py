"""When is each word said? For languages whose spelling the recogniser does not share with the script. usage: align.py <folder>   times voice.wav again and rewrites speech.json
The recording is cut at its pauses into short pieces, because a recogniser loses its way in a long one. Then the words that sound most alike are paired, in order."""
import difflib, json, pathlib, re, subprocess, sys, unicodedata
import numpy as np
from faster_whisper import WhisperModel
def cuts(a, sr=16000, most=11):
    """Pieces of up to most seconds, cut in the middle of pauses."""
    n = int(.02 * sr); e = np.sqrt(np.convolve(a ** 2, np.ones(n) / n, "same"))[::n]; quiet = e < max(.008, .06 * np.percentile(e, 95)); P = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if j - i >= 9: P.append((i + j) / 2 * .02)
            i = j
        else: i += 1
    out = [0.0]; end = len(a) / sr
    while end - out[-1] > most:
        fit = [p for p in P if out[-1] + 2 < p <= out[-1] + most] or [p for p in P if p > out[-1] + 2][:1]
        if not fit: break
        out.append(fit[-1])
    return list(zip(out, out[1:] + [end]))
def snap(a, T, sr=16000):
    """A recogniser counts the silence before a word as part of it. Start each word where the sound starts."""
    n = int(.02 * sr); e = np.sqrt(np.convolve(a ** 2, np.ones(n) / n, "same"))[::n]; quiet = e < max(.008, .06 * np.percentile(e, 95)); out = []
    for s, t in T:
        i, j = int(s / .02), min(int(t / .02), len(quiet)); gap = [k for k in range(i, j - 7) if quiet[k:k + 8].all()]          # a real pause inside the word: 0.16 s or more
        if gap:
            k = gap[0]
            while k < j and quiet[k]: k += 1
            if k * .02 - s > .1 and (gap[0] - i) * .02 < .15 and t - k * .02 > .05: s = k * .02 - .02
        out.append((s, t))
    return out
def times(a, words, lang="hi", size="small"):
    """a: mono, 16 kHz. words: the script in the letters the recogniser writes. Returns [(start, end)] and how many were heard."""
    m = WhisperModel(size, compute_type="int8"); H = []
    for s, e in cuts(a):
        seg, _ = m.transcribe(a[int(s * 16000):int(e * 16000)], language=lang, word_timestamps=True, condition_on_previous_text=False); H += [(w.word.strip(), w.start + s, w.end + s) for q in seg for w in q.words]
    alike = str.maketrans("खघछझठढथधफभशषणङञईऊऐऔ", "कगचजटडतदपबससनननइउएओ")          # near sounds count as the same: the recogniser often takes one for the other
    plain = lambda v: re.sub(r"[^\u0904-\u0939\u093e-\u094c]", "", unicodedata.normalize("NFD", v)).translate(alike); A, B = [plain(w) for w in words], [plain(h[0]) for h in H]; K = np.array([[difflib.SequenceMatcher(None, x, y, False).ratio() for y in B] for x in A]); G = np.zeros((len(A) + 1, len(B) + 1)); ok = K >= .5
    for i in range(len(A)):
        for j in range(len(B)): G[i + 1, j + 1] = max(G[i, j + 1], G[i + 1, j], G[i, j] + (K[i, j] if ok[i, j] else 0))
    T = [None] * len(A); i, j = len(A), len(B)
    while i and j:
        if ok[i - 1, j - 1] and abs(G[i, j] - G[i - 1, j - 1] - K[i - 1, j - 1]) < 1e-9: i -= 1; j -= 1; T[i] = H[j][1:]
        elif G[i, j] == G[i - 1, j]: i -= 1
        else: j -= 1
    heard = sum(t is not None for t in T); i = 0
    while i < len(T):                                         # words nobody heard share the time between their neighbours, longer words get more
        if T[i] is None:
            j = i
            while j < len(T) and T[j] is None: j += 1
            s, e = T[i - 1][1] if i else 0, T[j][0] if j < len(T) else len(a) / 16000; k = i
            if e - s < .06 * (j - i):                         # no room: take some from the word before and the word after
                if i: s = max(T[i - 1][0] + .08, e - .16 * (j - i + 1)); T[i - 1] = (T[i - 1][0], s)
                if j < len(T) and e - s < .06 * (j - i): e = min(T[j][1] - .04, s + .1 * (j - i)); T[j] = (e, T[j][1])
            L = [len(w) + 1 for w in words[i:j]]; t = s
            for k in range(i, j): d = (e - s) * L[k - i] / sum(L); T[k] = (t, t + d); t += d
            i = j
        else: i += 1
    return snap(a, T), heard
def sound(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], check=True, capture_output=True).stdout, np.int16).astype(np.float32) / 32768
if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]); E, a = json.loads((d / "episode.json").read_text()), sound(d / "voice.wav"); T, n = times(a, E["say"].split()); W = E["text"].split()
    (d / "speech.json").write_text(json.dumps({"duration": round(len(a) / 16000, 3), "words": [{"w": w, "s": round(float(s), 3), "e": round(float(e), 3)} for w, (s, e) in zip(W, T)], "mouth": []}, ensure_ascii=False, indent=1)); print(f"{n}/{len(W)} words heard")
