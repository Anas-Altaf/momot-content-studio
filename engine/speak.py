"""Voice, word timings and lip-sync cues for one episode. usage: speak.py <episode_dir>
Reads the text from episode.json and the voice from the persona in characters/ (voice.wav is the sample, voice.txt its words). Writes voice.wav and speech.json into the episode folder."""
import difflib, json, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel

ROOT = pathlib.Path(__file__).resolve().parents[1]
ep = pathlib.Path(sys.argv[1]).resolve(); E = json.loads((ep / "episode.json").read_text()); theme = ROOT / "themes" / E["theme"]; LG = json.loads((ROOT / f"languages/{E.get('language', 'en')}.json").read_text())
if "character" not in E and "narrator" not in E: E["narrator"] = LG["narrator"]; E["voice"] = {**LG["voice"], **E.get("voice", {})}          # a film that names nobody gets the voice of its language
who = ROOT / "characters" / E["character"] if "character" in E else next(q for q in (ROOT / "narrators" / E["narrator"], ROOT / "characters" / E["narrator"]) if q.exists())       # a persona, or only a voice: a narrator's, or one borrowed from a persona
V = {"speed": 1, "seed": 7, **json.loads(next(who.glob("*.json")).read_text())["voice"], **E.get("voice", {})}; text = E["text"]; UR = E.get("language") == "ur"; spoken = E["say"] if UR else text          # Urdu: "text" is what is read on screen, "say" is its sound in Hindi letters, word for word
if UR and len(text.split()) != len(spoken.split()): sys.exit(f"text has {len(text.split())} words, say has {len(spoken.split())}: they must match one to one")
for word, say in json.loads((theme / "pronunciation.json").read_text()).items() if not UR else []:
    spoken = re.sub(rf"\b{re.escape(word)}\b", say, spoken)
for ref, _ in E.get("pauses", []):                         # before the long recording, not after it
    w, _, nth = ref.partition("#"); n = text.split().count(w)
    if n < int(nth or 1): sys.exit(f"pauses: '{w}' is in the text {n} times, not {nth or 1}. Write the word with its full stop or comma, as in the text")
(ep / "_say.txt").write_text(spoken)
run = lambda *more: subprocess.Popen([ROOT / f".studio/voice{'-ur' * UR}/bin/python", ROOT / f"engine/voice{'_ur' * UR}.py", "say", who / "voice.wav", who / "voice.txt", ep / "_say.txt", ep / "_raw.wav", str(V["seed"]), *more], stderr=subprocess.DEVNULL)
if any([q.wait() for q in ([run("0", "1")] if UR else [run("0", "2"), run("1", "2")])]): sys.exit("the voice could not be recorded")
def tighten(w, sr, most=V.get("breath")):                      # "breath": 0.34 shortens every silence longer than that, for fast films
    if not most: return w
    q = np.convolve(np.abs(w), np.ones(int(.03 * sr)) / int(.03 * sr), "same") < .006; out = []; j = 0
    while j < len(w):
        k = j + (int(np.argmax(q[j:] != q[j])) or len(w) - j); h = int(most * sr / 2); out += [w[j:j + h], w[k - h:k]] if q[j] and k - j > (most + .06) * sr else [w[j:k]]; j = k
    return np.concatenate(out)
parts = sorted(ep.glob("_raw.wav.*.wav")); joined = []
for f in parts: w, sr = sf.read(f); joined += ([np.zeros(int((.16 if V.get("breath") else .22) * sr))] if joined else []) + [tighten(w, sr)]; f.unlink()
sf.write(ep / "_raw.wav", np.concatenate(joined), sr)
# never shift the pitch: it is what makes a voice sound unnatural. A small change of pace is safe.
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep / "_raw.wav", "-af", f"atempo={V['speed']}", "-ac", "1", ep / "voice.wav"], check=True); (ep / "_raw.wav").unlink(); (ep / "_say.txt").unlink(); audio, sr = sf.read(ep / "voice.wav")
pcm = ep / "_a.pcm"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep / "voice.wav", "-ac", "1", "-ar", "16000", "-f", "s16le", pcm], check=True)
a16 = np.fromfile(pcm, np.int16).astype(np.float32) / 32768
segs = [] if UR else WhisperModel("base.en", compute_type="int8").transcribe(a16, word_timestamps=True, initial_prompt=text)[0]          # Urdu has its own way: engine/align.py
heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
# keep the script's own spelling; take only the timing from what was heard
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower()); words = text.split(); times = [None] * len(words)
if UR: import align; times, found = align.times(a16, spoken.split())
for a, b, n in [] if UR else difflib.SequenceMatcher(None, [norm(w) for w in words], [norm(h[0]) for h in heard], False).get_matching_blocks():
    for i in range(n): times[a + i] = heard[b + i][1:]
matched = found if UR else sum(t is not None for t in times); end = len(audio) / sr; i = 0
while i < len(words):                                    # spread unmatched words over the gap around them
    if times[i] is None:
        j = i
        while j < len(words) and times[j] is None: j += 1
        s = times[i - 1][1] if i else 0; e = times[j][0] if j < len(words) else end
        for k in range(i, j): times[k] = (s + (e - s) * (k - i) / (j - i), s + (e - s) * (k - i + 1) / (j - i))
        i = j
    else: i += 1
import breath
audio, W, gone = breath.smooth(audio if audio.ndim == 1 else audio.mean(1), sr, [{"w": w, "s": float(t[0]), "e": float(t[1])} for w, t in zip(words, times)]); times = [(w["s"], w["e"]) for w in W]; end = len(audio) / sr          # a person does not stop for breath after one small word
if gone: sf.write(ep / "voice.wav", audio, sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep / "voice.wav", "-ac", "1", "-ar", "16000", "-f", "s16le", pcm], check=True)
for ref, sec in E.get("pauses", []):                       # silence after a word, so a picture can speak: [["this.", 1.2]], or [["name.#2", 1.2]] for the second "name."
    ref, _, nth = ref.partition("#"); hits = [k for k, w in enumerate(words) if w == ref]; n = int(nth or 1)
    if len(hits) < n: sys.exit(f"pauses: '{ref}' is spoken {len(hits)} times, not {n}. Write the word with its full stop or comma, as in the text")
    i = hits[n - 1]; x = times[i][1]; y = times[i + 1][0] if i + 1 < len(words) else end; w = np.abs(audio[int(x * sr):int(y * sr)]); q = int(.02 * sr); cut = int(x * sr) + (int(np.argmin(np.convolve(w, np.ones(q), "same"))) if len(w) > q else 0)
    audio = np.concatenate([audio[:cut], np.zeros(int(sec * sr)), audio[cut:]]); times = [t if k <= i else (t[0] + sec, t[1] + sec) for k, t in enumerate(times)]; end += sec; sf.write(ep / "voice.wav", audio, sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep / "voice.wav", "-ac", "1", "-ar", "16000", "-f", "s16le", pcm], check=True)
mouth = []
if "character" in E:                                       # only a face needs lip sync
    subprocess.run(["node", ROOT / "engine/lipsync.mjs", pcm, text, ep / "_m.json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); mouth = json.loads((ep / "_m.json").read_text()); (ep / "_m.json").unlink()
pcm.unlink()
json.dump({"duration": round(end, 3), "words": [{"w": w, "s": round(float(t[0]), 3), "e": round(float(t[1]), 3)} for w, t in zip(words, times)], "mouth": mouth}, open(ep / "speech.json", "w"), indent=1)
print(f"speech {end:.2f}s, {matched}/{len(words)} words matched, {len(mouth)} mouth cues")
if matched < .8 * len(words): sys.exit("Too few words matched: listen to voice.wav and check pronunciation.json")
