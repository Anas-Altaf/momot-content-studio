"""Voice, word timings and lip-sync cues for one episode. usage: speak.py <episode_dir>
Reads the text from episode.json and the voice from the persona in characters/. Writes voice.wav and speech.json into the episode folder."""
import difflib, json, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel

ROOT = pathlib.Path(__file__).resolve().parents[1]; K = ROOT / ".studio/kokoro"
ep = pathlib.Path(sys.argv[1]).resolve(); E = json.loads((ep / "episode.json").read_text()); theme = ROOT / "themes" / E["theme"]
V = {"speed": 1, "pitch": 1, **json.loads((ROOT / "characters" / E["character"] / "character.json").read_text())["voice"], **E.get("voice", {})}; text = E["text"]; spoken = text
for word, say in json.loads((theme / "pronunciation.json").read_text()).items():
    spoken = re.sub(rf"\b{re.escape(word)}\b", say, spoken)
np.savez(ep / "_v.npz", **{V["id"]: np.fromfile(K / f"{V['id']}.bin", dtype=np.float32).reshape(-1, 1, 256)})
audio, sr = Kokoro(str(K / "model.onnx"), str(ep / "_v.npz")).create(spoken, voice=V["id"], speed=V["speed"], lang=V["lang"])
(ep / "_v.npz").unlink(); sf.write(ep / "_raw.wav", audio, sr)
# pitch moves the whole voice, body included, so a higher setting sounds younger rather than sped up
fx = [f"rubberband=pitch={V['pitch']}:formant=shifted:pitchq=quality"] if V["pitch"] != 1 else []
if V.get("effect") == "robot": fx += ["asplit[a][b];[b]adelay=11,volume=.55[c];[a][c]amix=inputs=2:normalize=0,flanger=delay=2:depth=1.2:speed=.6,highpass=f=170,equalizer=f=2300:t=q:w=1.1:g=4,volume=.8"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep / "_raw.wav", "-filter_complex", ",".join(fx) or "anull", "-ar", str(sr), "-ac", "1", ep / "voice.wav"], check=True); (ep / "_raw.wav").unlink(); audio, sr = sf.read(ep / "voice.wav")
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
subprocess.run(["node", ROOT / "engine/lipsync.mjs", pcm, text, ep / "_m.json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
mouth = json.loads((ep / "_m.json").read_text()); (ep / "_m.json").unlink(); pcm.unlink()
json.dump({"duration": round(end, 3), "words": [{"w": w, "s": round(float(t[0]), 3), "e": round(float(t[1]), 3)} for w, t in zip(words, times)], "mouth": mouth}, open(ep / "speech.json", "w"), indent=1)
print(f"speech {end:.2f}s, {matched}/{len(words)} words matched, {len(mouth)} mouth cues")
if matched < .8 * len(words): sys.exit("Too few words matched: listen to voice.wav and check pronunciation.json")
