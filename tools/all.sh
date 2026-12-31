#!/usr/bin/env bash
# One film in every shape and language you ask for, one after another. usage: all.sh <episode_dir> <vertical,landscape,square,portrait> [pairs...]
# For each: the finished film, a smaller one to send (-share), and a sheet with every second (-sheet.jpg) to look at before anybody else does. The single frames are thrown away.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; EP="$(realpath "$1")"; N="$(basename "$EP")"; IFS=, read -ra F <<<"$2"; shift 2; bad=0; mkdir -p "$ROOT/work"
exec 8>"$ROOT/work/_queue"; flock 8          # one film after another: started together, they wait for their turn
for f in "${F[@]}"; do for p in "${@:-en-en}"; do
  D="$EP/langs/$N-$p"; O="$D/$N-$p-$f"
  if ! "$ROOT/tools/pair.sh" "$EP" "$p" "$f" render >"$ROOT/work/all-$N-$p-$f.log" 2>&1; then echo "FAILED $f $p"; grep -E 'to fix|^ +[0-9.]+ s|rror|not made|names' "$ROOT/work/all-$N-$p-$f.log" | head -8; bad=1; continue; fi
  case $f in vertical) t="scale=150:-1,tile=16x"; c=16;; landscape) t="scale=300:-1,tile=8x"; c=8;; *) t="scale=200:-1,tile=12x"; c=12;; esac; s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O.mp4"); r=$(( (${s%.*} + c) / c ))
  ffmpeg -v error -y -i "$O.mp4" -c:v libx264 -preset veryfast -crf 22 -maxrate 7M -bufsize 14M -c:a copy -movflags +faststart "$O-share.mp4"; ffmpeg -v error -y -i "$O.mp4" -vf "fps=1,$t$r" -frames:v 1 -q:v 3 "$O-sheet.jpg"; rm -rf "$D/frames-$f"; echo "DONE $f $p ${s%.*}s"
done; done; exit $bad
