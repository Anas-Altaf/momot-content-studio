"""How loud may music be under a voice? Measured, never guessed. For themes that have music; night-board has none.
usage: music.py level <episode_dir>      prints the volume for the mix"""
import json, pathlib, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
# ---------- how loud may it be?
SPEAK, GAPS = 22.0, -13.0          # the voice stands this far above the music while somebody speaks; in the gaps the music stays this far below the voice
VOICE = "[0:a]aresample=48000,adelay={lead},highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:makeup=2,pan=stereo|c0=c0|c1=c0"; DUCK = "sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300"
def heard(ep, vol, lead):
    """Voice against music as an ear on a phone gets them: (while speaking, in the gaps), in dB."""
    run = lambda fc: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", ep / "voice.wav", "-i", ep / "music.wav", "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-ar", "24000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); V = VOICE.format(lead=round(lead * 1000)); v = run(V + "[o]"); m = run(V + f",asplit[v][k];[v]anullsink;[1:a]volume={vol}[m];[m][k]{DUCK}[o]")
    K = butter(2, [150, 9000], "band", fs=24000, output="sos"); n = min(len(v), len(m)); v, m = sosfilt(K, v[:n]), sosfilt(K, m[:n]); on = np.zeros(n, bool); db = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12)
    for w in json.loads((ep / "speech.json").read_text())["words"]: on[int((w["s"] + lead) * 24000):int((w["e"] + lead) * 24000)] = True
    act = ~on & (np.convolve(np.abs(m), np.ones(2400) / 2400, "same") > 1e-5); return db(v[on]) - db(m[on]), (db(m[act]) if act.any() else -99) - db(v[on])
def level(ep, lead, most=.42):
    """The volume at which the music carries the film and never fights the voice. Loudness is measured, never guessed."""
    vol = most
    for _ in range(5):
        a, b = heard(ep, vol, lead); over = max(SPEAK - a, b - GAPS)
        if over <= .2: break
        vol *= 10 ** (-(over + .1) / 20)
    else: sys.exit(f"the music stays too loud: {a:.1f} dB under the voice")
    print(f"music at {vol:.2f}: voice {a:.0f} dB above it while speaking, {-b:.0f} dB in the gaps", file=sys.stderr); return vol
if __name__ == "__main__": E = json.loads((pathlib.Path(sys.argv[2]) / "episode.json").read_text()); print(f"{level(pathlib.Path(sys.argv[2]), E.get('lead', .5)):.4f}")
