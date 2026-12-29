#!/usr/bin/env bash
# Assemble an episode after perform.py. usage: finish.sh <theme_dir> <episode_dir> <format>
# frames -> host video -> 2D layer -> voice + music mix -> <episode>/<name>-<format>.mp4
set -euo pipefail
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; T="$(realpath "$1")"; EP="$(realpath "$2")"; F="$3"; PY="$ROOT/.studio/py/bin/python"
read -r W H FPS LUFS TP LEAD DUR LEADMS POPS END < <("$PY" - "$T" "$EP" "$F" <<'PYEOF'
import json, sys, pathlib
t, e, f = sys.argv[1:]; T = json.load(open(t + "/theme.json")); E = json.load(open(e + "/episode.json")); S = json.load(open(e + "/speech.json"))
l = E.get("lead", .35); W, H = T["formats"][f]["size"]; M = T["motion"]; n = 0; pops = []
for c in E["captions"][:]:
    a, _, b = c.partition("|"); pops.append(round(S["words"][n + (len(a.split()) if b else 0)]["s"] + l, 2)); n += len(c.replace("|", " ").split())
print(W, H, M["fps"] // M["characterStep"], T["audio"]["loudnessLUFS"], T["audio"]["truePeakDB"], l, round(l + S["duration"] + E.get("tail", .9), 3), round(l * 1000), ",".join(map(str, pops)), round(l + S["duration"] + .1, 2))
PYEOF
)
ffmpeg -v error -y -framerate "$FPS" -pattern_type glob -i "$EP/frames-$F/f*.png" -vf "scale=$W:$H:flags=lanczos,fps=24,tpad=stop_mode=clone:stop_duration=1" -t "$DUR" -c:v libx264 -crf 14 -g 12 -pix_fmt yuv420p "$EP/host-$F.mp4"
"$PY" "$T/motion/build.py" "$EP" "$F"
"$PY" "$T/audio/music.py" "$DUR" "$EP/music.wav" --pops "$POPS" --end "$END"
(cd "$EP/motion-$F" && "$ROOT/.studio/node/node_modules/.bin/hyperframes" render -f 24 -o "$EP/_v.mp4" --quiet >"$EP/_render.log" 2>&1) || { tail -20 "$EP/_render.log"; exit 1; }
ffmpeg -v error -y -i "$EP/voice.wav" -i "$EP/music.wav" -filter_complex "[0:a]aresample=48000,adelay=$LEADMS,apad=whole_dur=$DUR,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:makeup=2,pan=stereo|c0=c0|c1=c0,asplit[v][k];[1:a]volume=0.5[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=250[d];[v][d]amix=inputs=2:normalize=0,loudnorm=I=$LUFS:TP=$TP:LRA=11[a]" -map "[a]" -t "$DUR" -ar 48000 "$EP/_mix.wav"
OUT="$EP/$(basename "$EP")-$F.mp4"
ffmpeg -v error -y -i "$EP/_v.mp4" -i "$EP/_mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -t "$DUR" "$OUT"
rm -f "$EP/_v.mp4" "$EP/_mix.wav" "$EP/_render.log"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E 'Duration|^ +(I|Peak):'
echo "$OUT"
