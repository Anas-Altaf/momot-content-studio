#!/usr/bin/env bash
# See movement: ten frames a second from a stretch of a finished or draft video. usage: strip.sh <video.mp4> <start second> [seconds]
set -euo pipefail
L="${3:-2.4}"; N=$(awk "BEGIN{print int($L * 10)}"); W=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$1" | awk -F, '{print ($1 > $2) ? "420 6" : "200 12"}'); read -r S C <<<"$W"
OUT="$(dirname "$(realpath "$1")")/look-strip.jpg"; ffmpeg -v error -y -ss "$2" -t "$L" -i "$1" -vf "fps=10,scale=$S:-1,tile=${C}x$(((N + C - 1) / C)):padding=3:color=white" -frames:v 1 "$OUT"; echo "$OUT"
