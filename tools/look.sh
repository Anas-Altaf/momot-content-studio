#!/usr/bin/env bash
# See chosen moments of a Signal film on one sheet, in seconds. usage: look.sh <episode_dir> <0.5,2,4.5> [format] [columns]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; EP="$(realpath "$1")"; F="${3:-landscape}"; N=$(tr ',' '\n' <<<"$2" | wc -l); C="${4:-3}"; [ "$F" = vertical ] && C="${4:-6}"
"$ROOT/.studio/py/bin/python" "$ROOT/engine/motion/build.py" "$EP" "$F"; node "$ROOT/engine/motion/render.mjs" "$EP" "$F" --at "$2" --out "$EP/_look" --scale .5 >/dev/null
ffmpeg -v error -y -pattern_type glob -i "$EP/_look/*.png" -vf "scale=$((2560 / C)):-1,tile=${C}x$(((N + C - 1) / C)):padding=4:color=white" -frames:v 1 "$EP/look-$F.jpg"; rm -rf "$EP/_look"; echo "$EP/look-$F.jpg"
