#!/usr/bin/env bash
# Draw themes/signal/subthemes/<name>/range.html, wide and tall, into range.jpg: proof that a kit carries any subject. usage: range.sh <sub-theme>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; D="$ROOT/themes/signal/subthemes/$1"; T=0.5,1.5,2.5,3.5
for F in landscape vertical; do W="$ROOT/work/range-$1-$F"; rm -rf "$W"; mkdir -p "$W"; echo "{\"theme\":\"signal\",\"subtheme\":\"$1\",\"text\":\"\",\"lead\":0,\"tail\":4}" >"$W/episode.json"; echo '{"duration":0.1,"words":[],"mouth":[]}' >"$W/speech.json"; cp "$D/range.html" "$W/film.html"; ("$ROOT/.studio/py/bin/python" "$ROOT/engine/motion/build.py" "$W" $F >/dev/null; node "$ROOT/engine/motion/render.mjs" "$W" $F --at $T --out "$W/at" --scale 1 >/dev/null) & done; wait
P="$ROOT/work/range-$1"; ffmpeg -v error -y -pattern_type glob -i "$P-landscape/at/*.png" -vf "scale=960:540,tile=2x2:padding=10:color=0x333338" -frames:v 1 "$P-l.png"; ffmpeg -v error -y -pattern_type glob -i "$P-vertical/at/*.png" -vf "scale=-1:810,tile=4x1:padding=10:color=0x333338" -frames:v 1 "$P-v.png"
ffmpeg -v error -y -i "$P-l.png" -i "$P-v.png" -filter_complex "[1]scale=1930:-1[v];[0][v]vstack" -frames:v 1 -q:v 3 "$D/range.jpg"; echo "$D/range.jpg"
