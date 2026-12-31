"""The studio's voices. Each persona has a recorded sample (characters/<name>/voice.wav) made once by design(); every script is then
spoken in that same voice by say(). Runs on this computer with Qwen3-TTS (Apache 2.0), in its own Python in .studio/voice.

usage: voice.py say <sample.wav> <sample text file> <script text file> <out.wav> [seed] [slot of]
       voice.py design <script text file> <description text file> <out.wav> [seed]"""
import os, pathlib, re, sys
os.environ.update(GOMP_SPINCOUNT="0", OMP_WAIT_POLICY="PASSIVE", KMP_BLOCKTIME="0")          # before torch: threads that wait must sleep, or two jobs at once crawl
import numpy as np, soundfile as sf, torch
ROOT = pathlib.Path(__file__).resolve().parents[1]; M = ROOT / ".studio/voice-models"
def load(kind): from qwen_tts import Qwen3TTSModel; return Qwen3TTSModel.from_pretrained(str(M / kind), device_map="cpu", dtype=torch.bfloat16)
def tidy(w, sr):
    """Cut silence at both ends, set an even level and soften the edges."""
    w = np.asarray(w, np.float32); e = np.convolve(np.abs(w), np.ones(int(.02 * sr)) / int(.02 * sr), "same"); on = np.where(e > .012 * max(e.max(), 1e-6) + .002)[0]
    if len(on): w = w[max(0, on[0] - int(.05 * sr)):on[-1] + int(.12 * sr)]
    w = w * (.09 / max(float(np.sqrt(np.mean(w[np.abs(w) > .01] ** 2))) if (np.abs(w) > .01).any() else .09, 1e-4)); n = int(.012 * sr); w[:n] *= np.linspace(0, 1, n); w[-n:] *= np.linspace(1, 0, n); return np.clip(w, -.98, .98)
def pieces(text, limit=230):
    """Whole sentences, joined up to a comfortable breath."""
    out = []
    for s in re.findall(r"[^.!?]+[.!?]+[\"')\]]*|\S[^.!?]*$", text.strip()):
        s = s.strip()
        if out and len(out[-1]) + len(s) < limit: out[-1] += " " + s
        else: out.append(s)
    return out
def speak(make, text, seed):
    """Say it once; if the model rambles past a sensible length, try again with another seed."""
    lim = len(text) / 8 + 3                                       # seconds: about 15 characters are spoken each second, fewer by a slow voice
    for k in range(5):
        torch.manual_seed(seed + 100 * k); w, sr = make(max_new_tokens=int(lim * 12.5)); d = len(w[0]) / sr
        if d < lim * .97 and d > len(text) / 28: break
    return tidy(w[0], sr), sr
if __name__ == "__main__":
    cmd, *a = sys.argv[1:]; torch.set_num_threads(2 if len(a) > 6 else 4); read = lambda f: pathlib.Path(f).read_text().strip(); seed = int(a[4 if cmd == "say" else 3]) if len(a) > (4 if cmd == "say" else 3) else 7
    if cmd == "design": m = load("VoiceDesign"); t = read(a[0]); w, sr = speak(lambda **k: m.generate_voice_design(text=t, language="English", instruct=read(a[1]), **k), t, seed); sf.write(a[2], w, sr); print(f"VOICE {len(w) / sr:.1f}s")
    else:
        m = load("Base"); p = m.create_voice_clone_prompt(ref_audio=a[0], ref_text=read(a[1]), x_vector_only_mode=False); parts = []
        slot, of = (int(a[5]), int(a[6])) if len(a) > 6 else (0, 1)          # several processes can share one script: each takes every n-th piece
        for i, s in enumerate(pieces(read(a[2]))):
            if i % of != slot: continue
            w, sr = speak(lambda **k: m.generate_voice_clone(text=s, language="English", voice_clone_prompt=p, **k), s, seed)
            if of > 1: sf.write(f"{a[3]}.{i:03d}.wav", w, sr); print(f"VOICE {i + 1} {len(w) / sr:.1f}s", flush=True); continue
            parts += ([np.zeros(int(.22 * sr), np.float32)] if i else []) + [w]; print(f"VOICE {i + 1} {len(w) / sr:.1f}s", flush=True)
        if of == 1: sf.write(a[3], np.concatenate(parts), sr)
