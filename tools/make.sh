#!/usr/bin/env bash
# Make an episode from its script. usage: make.sh <episode_dir> [format] [voice|render|finish|sound|draft]
# "draft" makes a small, rough version quickly, to test a video before the long render.
# With no step it does all three. "finish" alone is quick: use it after changing captions, graphics or music.
set -euo pipefail
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; EP="$(realpath "$1")"; F="${2:-landscape}"; STEP="${3:-all}"; D=""; FLAG=""; [ "$STEP" = draft ] && { D="-draft"; FLAG="--draft"; }; PY="$ROOT/.studio/py/bin/python"; HF="$ROOT/.studio/node/node_modules/.bin/hyperframes"
if [ "$STEP" = voice ] || [ "$STEP" = all ]; then "$PY" "$ROOT/engine/speak.py" "$EP" 2>&1 | tail -1; fi
if [ "$STEP" = draft ] && [ ! -f "$EP/speech.json" ]; then "$PY" "$ROOT/engine/speak.py" "$EP" 2>&1 | tail -1; fi
mix() { # mix <seconds> <loudness> <peak> <lead in ms>: voice, music and effects into _mix.wav
  local DUR=$1 LUFS=$2 TP=$3 LEADMS=$4
  local MV G; MV="$("$PY" -P "$ROOT/engine/music.py" level "$EP")" || exit 1
  ffmpeg -v error -y -i "$EP/voice.wav" -i "$EP/music.wav" -i "$EP/sfx.wav" -filter_complex "[0:a]aresample=48000,adelay=$LEADMS,apad=whole_dur=$DUR,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:makeup=2,pan=stereo|c0=c0|c1=c0,asplit=3[v][k][k2];[1:a]volume=$MV[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300[d];[2:a]volume=1.0[x];[x][k2]sidechaincompress=threshold=0.06:ratio=2:attack=10:release=200[y];[v][d][y]amix=inputs=3:normalize=0[a]" -map "[a]" -t "$DUR" -ar 48000 -c:a pcm_f32le "$EP/_pre.wav"
  # one gain for the whole film: a loudness filter that follows the sound would lift the music in every gap
  G="$(ffmpeg -hide_banner -i "$EP/_pre.wav" -af ebur128 -f null - 2>&1 | awk -v want="$LUFS" '/^ +I:/{v=$2} END{print want-v}')"
  ffmpeg -v error -y -i "$EP/_pre.wav" -af "volume=${G}dB,alimiter=limit=$(awk -v t="$TP" 'BEGIN{print 10^((t-.3)/20)}'):level=0:attack=3:release=60" -ar 48000 "$EP/_mix.wav"; rm -f "$EP/_pre.wav"
}
deliver() { # join picture and sound, then report length and loudness
  OUT="$EP/$(basename "$EP")-$F$D.mp4"; ffmpeg -v error -y -i "$EP/_v.mp4" -i "$EP/_mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -t "$DUR" "$OUT"; rm -f "$EP"/_v.mp4 "$EP"/_mix.wav "$EP"/_render.log
  ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E 'Duration|^ +(I|Peak):'; echo "$OUT"; }

# ---------- themes without characters: the film is a page, drawn frame by frame
LOOK="$("$PY" -c "import json,sys;E=json.load(open(sys.argv[2]+'/episode.json'));print(json.load(open(sys.argv[1]+'/themes/'+E['theme']+'/theme.json')).get('look',''))" "$ROOT" "$EP")"
if [ "$LOOK" = motion ]; then
  [ "$STEP" = voice ] && exit 0
  exec 9>"$EP/_lock"; flock 9          # two jobs on one film would write over each other: the second waits
  "$PY" "$ROOT/engine/motion/build.py" "$EP" "$F"
  if [ "$STEP" = render ] || [ "$STEP" = all ]; then "$PY" -P "$ROOT/engine/motion/review.py" "$EP" "$F" || { echo "NOT RENDERED: fix the lines above, or say in episode.json, under accept, why one is on purpose" >&2; exit 1; }; fi
  node "$ROOT/engine/motion/render.mjs" "$EP" "$F" --cues; { "$PY" "$ROOT/engine/score.py" "$EP" "$F" || { echo "SOUND FAILED: see the lines above" >&2; exit 1; }; } & SOUND=$!
  if [ "$STEP" = sound ]; then wait $SOUND || exit 1; else
  if [ "$STEP" != finish ]; then rm -rf "$EP/frames-$F$D"; fi
  node "$ROOT/engine/motion/render.mjs" "$EP" "$F" $FLAG; wait $SOUND || exit 1; fi
  read -r W H FPS LUFS TP LEADMS DUR < <("$PY" -c "
import json,sys; r,e,f=sys.argv[1:]; E=json.load(open(e+'/episode.json')); T=json.load(open(f\"{r}/themes/{E['theme']}/theme.json\")); w,h=T['formats'][f]['size']; print(w,h,T['motion']['fps'],T['audio']['loudnessLUFS'],T['audio']['truePeakDB'],round(E.get('lead',.5)*1000),json.load(open(f'{e}/cues-{f}.json'))['dur'])" "$ROOT" "$EP" "$F"); [ -n "$D" ] && FPS=15
  O="$EP/$(basename "$EP")-$F"; if [ "$STEP" = sound ]; then ffmpeg -v error -y -i "$O.mp4" -map 0:v -c copy "$EP/_v.mp4"; else ffmpeg -v error -y -framerate "$FPS" -i "$EP/frames-$F$D/f%05d.jpg" -vf "scale=$W:$H:flags=lanczos:in_range=pc:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 17 -maxrate 20M -bufsize 40M -color_range tv "$EP/_v.mp4"; fi
  mix "$DUR" "$LUFS" "$TP" "$LEADMS"; deliver
  if [ "$STEP" = sound ] && [ -f "$O-share.mp4" ]; then ffmpeg -v error -y -i "$O-share.mp4" -i "$O.mp4" -map 0:v -map 1:a -c copy -movflags +faststart "$O-s.mp4" && mv "$O-s.mp4" "$O-share.mp4"; fi; exit 0
fi

# ---------- themes with characters
if [ "$STEP" = render ] || [ "$STEP" = all ] || [ -n "$D" ]; then "$PY" "$ROOT/engine/stage.py" "$EP" "$F" $FLAG 2>&1 | grep -E --line-buffered 'frames,|RESULT|rror|unknown|not in'; fi
[ "$STEP" = finish ] || [ "$STEP" = all ] || [ -n "$D" ] || exit 0
"$PY" "$ROOT/engine/stage.py" "$EP" "$F" --plan 2>&1 | grep -E 'rror|unknown|not in' && exit 1
read -r W H FPS LUFS TP LEADMS DUR < <("$PY" -c "
import json,sys,pathlib
r,e,f=sys.argv[1:]; E=json.load(open(e+'/episode.json')); T=json.load(open(f\"{r}/themes/{E['theme']}/theme.json\")); P=json.load(open(f'{e}/plan-{f}.json')); w,h=T['formats'][f]['size']
print(w,h,T['motion']['fps']//T['motion'].get('characterStep',1),T['audio']['loudnessLUFS'],T['audio']['truePeakDB'],round(P['lead']*1000),P['dur'])" "$ROOT" "$EP" "$F"); [ -n "$D" ] && FPS=12
ffmpeg -v error -y -framerate "$FPS" -pattern_type glob -i "$EP/frames-$F$D/f*.png" -vf "scale=$W:$H:flags=lanczos,unsharp=5:5:0.35,fps=24,tpad=stop_mode=clone:stop_duration=1" -t "$DUR" -c:v libx264 -crf 14 -g 12 -pix_fmt yuv420p "$EP/host-$F.mp4"
"$PY" "$ROOT/engine/graphics.py" "$EP" "$F"; "$PY" "$ROOT/engine/sound.py" "$EP" "$F"
(cd "$EP/motion-$F" && "$HF" render -f 24 -o "$EP/_v.mp4" --quiet >"$EP/_render.log" 2>&1) || { tail -20 "$EP/_render.log"; exit 1; }
mix "$DUR" "$LUFS" "$TP" "$LEADMS"; deliver
