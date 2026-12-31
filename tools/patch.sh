#!/usr/bin/env bash
# Redraw only some seconds of a finished Signal film after a small change to its film.html. usage: patch.sh <episode_dir> <format> <from> <to>
# Safe only if the change shows nowhere else. The sound is always made again.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; EP="$(realpath "$1")"; D="$EP/frames-$2"; [ -d "$D" ] || { echo "no frames in $D: render the film first"; exit 1; }
FPS=$(node -e 'const T=require(process.argv[1]);console.log(T.motion.fps)' "$ROOT/themes/signal/theme.json"); for i in $(seq "$(awk "BEGIN{print int($3*$FPS)+1}")" "$(awk "BEGIN{print int($4*$FPS)+1}")"); do rm -f "$D/f$(printf %05d "$i").jpg"; done
"$ROOT/tools/make.sh" "$EP" "$2" finish
