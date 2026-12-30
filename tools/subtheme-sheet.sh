#!/usr/bin/env bash
# Draw the picture sheet of a sub-theme: icons, parts and a scene. usage: subtheme-sheet.sh <sub-theme>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; N="$1"; D="$ROOT/themes/signal/subthemes/$N"; W="$ROOT/work/sheet-$N"; rm -rf "$W"; mkdir -p "$W"
echo "{\"theme\":\"signal\",\"subtheme\":\"$N\",\"text\":\"\",\"lead\":0,\"tail\":3}" >"$W/episode.json"; echo '{"duration":0.1,"words":[],"mouth":[]}' >"$W/speech.json"; cp "$ROOT/themes/signal/subthemes/sheet.html" "$W/film.html"
"$ROOT/.studio/py/bin/python" "$ROOT/engine/motion/build.py" "$W" landscape >/dev/null; node "$ROOT/engine/motion/render.mjs" "$W" landscape --at 0.5,1.5,2.5 --out "$W/at" --scale 1 >/dev/null
ffmpeg -v error -y -pattern_type glob -i "$W/at/*.png" -vf "scale=1600:-1,tile=1x3:padding=8:color=white" -frames:v 1 -q:v 3 "$D/sheet.jpg"; echo "$D/sheet.jpg"
