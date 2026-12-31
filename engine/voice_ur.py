"""The studio's Urdu voice. Same personas, same samples, same way of calling as voice.py. Runs on this computer with Chatterbox Multilingual (MIT), in its own Python in .studio/voice-ur.
The model reads Hindi letters, so it is given the sound of the Urdu text in them: "say" in episode.json. Spoken Urdu and Hindi share their sounds; the dotted letters (क़ ख़ ग़ ज़ फ़) keep the Urdu ones.

usage: voice_ur.py say <sample.wav> <sample text file> <sounds file> <out.wav> [seed] [slot of]"""
import os, pathlib, re, sys
os.environ.update(GOMP_SPINCOUNT="0", OMP_WAIT_POLICY="PASSIVE", KMP_BLOCKTIME="0")          # before torch: threads that wait must sleep, or two jobs at once crawl
import numpy as np, soundfile as sf, torch
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from voice import tidy
M = pathlib.Path(__file__).resolve().parents[1] / ".studio/voice-models/chatterbox"
def load():
    from safetensors.torch import load_file; import chatterbox.mtl_tts as X
    w = lambda n: load_file(M / n); ve = X.VoiceEncoder(); ve.load_state_dict(w("ve.safetensors")); t3 = X.T3(X.T3Config.multilingual()); s = w("t3_hi.safetensors"); t3.load_state_dict(s.get("model", [s])[0] if "model" in s else s); g = X.S3Gen(); g.load_state_dict(w("s3gen_v3.safetensors"), strict=False)
    slow = t3.inference
    def quick(*a, **k):
        with torch.autocast("cpu", dtype=torch.bfloat16): return slow(*a, **k)          # several times faster on processors that have it
    t3.inference = quick
    return X.ChatterboxMultilingualTTS(t3.eval(), g.eval(), ve.eval(), X.MTLTokenizer(str(M / "grapheme_mtl_merged_expanded_v1.json")), "cpu")
def pieces(text, limit=170):
    out = []
    for s in re.findall(r"[^।?!]+[।?!]+|\S[^।?!]*$", text.strip()):
        s = s.strip()
        if out and len(out[-1]) + len(s) < limit: out[-1] += " " + s
        else: out.append(s)
    return out
if __name__ == "__main__":
    a = sys.argv[2:]; seed = int(a[4]) if len(a) > 4 else 7; slot, of = (int(a[5]), int(a[6])) if len(a) > 6 else (0, 1); torch.set_num_threads(2 if of > 1 else 4)
    m = load(); m.prepare_conditionals(a[0], exaggeration=.5); parts = []
    for i, s in enumerate(pieces(pathlib.Path(a[2]).read_text())):
        if i % of != slot: continue
        n = len(re.sub(r"[\W\u093c-\u094d\u0900-\u0903]", "", s))                        # letters without vowel signs
        for k in range(4):                                                          # too short or too long means words were lost or invented: say it again
            torch.manual_seed(seed + 100 * k); w = m.generate(s, "hi", exaggeration=.5, cfg_weight=.3, temperature=.7)[0].numpy(); d = len(w) / m.sr
            if n / 16 < d < n / 5 + 2: break
        w = tidy(w, m.sr); print(f"VOICE {i + 1} {len(w) / m.sr:.1f}s", flush=True)
        if len(a) > 6: sf.write(f"{a[3]}.{i:03d}.wav", w, m.sr)
        else: parts += ([np.zeros(int(.2 * m.sr), np.float32)] if i else []) + [w]
    if len(a) <= 6: sf.write(a[3], np.concatenate(parts), m.sr)
