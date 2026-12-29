"""Voice, word timings and lip-sync cues for one episode. usage: speak.py <theme_dir> <episode_dir>
Reads episode.json (text) and theme.json (voice). Writes voice.wav and speech.json into the episode folder."""
import difflib, json, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel

ROOT = pathlib.Path(__file__).resolve().parents[1]; K = ROOT / ".studio/kokoro"
theme, ep = (pathlib.Path(p).resolve() for p in sys.argv[1:3])
T = json.loads((theme / "theme.json").read_text()); E = json.loads((ep / "episode.json").read_text())
V = {**T["voice"], **E.get("voice", {})}; text = E["text"]; spoken = text
for word, say in json.loads((theme / "audio/pronunciation.json").read_text()).items():
    spoken = re.sub(rf"\b{re.escape(word)}\b", say, spoken)
np.savez(ep / "_v.npz", **{V["id"]: np.fromfile(K / f"{V['id']}.bin", dtype=np.float32).reshape(-1, 1, 256)})
audio, sr = Kokoro(str(K / "model.onnx"), str(ep / "_v.npz")).create(spoken, voice=V["id"], speed=V["speed"], lang=V["lang"])
(ep / "_v.npz").unlink(); sf.write(ep / "voice.wav", audio, sr)
pcm = ep / "_a.pcm"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep / "voice.wav", "-ac", "1", "-ar", "16000", "-f", "s16le", pcm], check=True)
a16 = np.fromfile(pcm, np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel("base.en", compute_type="int8").transcribe(a16, word_timestamps=True, initial_prompt=text)
heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
# keep the script's own spelling; take only the timing from what was heard
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower()); words = text.split(); times = [None] * len(words)
for a, b, n in difflib.SequenceMatcher(None, [norm(w) for w in words], [norm(h[0]) for h in heard], False).get_matching_blocks():
    for i in range(n): times[a + i] = heard[b + i][1:]
matched = sum(t is not None for t in times); end = len(audio) / sr; i = 0
while i < len(words):                                    # spread unmatched words over the gap around them
    if times[i] is None:
        j = i
        while j < len(words) and times[j] is None: j += 1
        s = times[i - 1][1] if i else 0; e = times[j][0] if j < len(words) else end
        for k in range(i, j): times[k] = (s + (e - s) * (k - i) / (j - i), s + (e - s) * (k - i + 1) / (j - i))
        i = j
    else: i += 1
subprocess.run(["node", ROOT / "tools/lipsync.mjs", pcm, text, ep / "_m.json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
mouth = json.loads((ep / "_m.json").read_text()); (ep / "_m.json").unlink(); pcm.unlink()
json.dump({"duration": round(end, 3), "words": [{"w": w, "s": round(float(t[0]), 3), "e": round(float(t[1]), 3)} for w, t in zip(words, times)], "mouth": mouth}, open(ep / "speech.json", "w"), indent=1)
print(f"speech {end:.2f}s, {matched}/{len(words)} words matched, {len(mouth)} mouth cues")
if matched < .8 * len(words): sys.exit("Too few words matched: listen to voice.wav and check pronunciation.json")
