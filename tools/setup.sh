#!/usr/bin/env bash
# Installs the free, local studio stack into .studio/ (not committed). Safe to run again.
# Needs: Linux x86_64, Python 3.13, Node 22, ffmpeg.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .studio/node
PY=$(command -v python3.13 || command -v python3)
"$PY" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 13))' || { echo "Python 3.13 is needed. Found: $("$PY" --version)"; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is needed. Please install it first."; exit 1; }
command -v node >/dev/null || { echo "Node 22 is needed. Please install it first."; exit 1; }
[ -x .studio/py/bin/python ] || "$PY" -m venv .studio/py
.studio/py/bin/pip install -q -r tools/requirements.txt &
P1=$!
[ -f .studio/node/package.json ] || (cd .studio/node && npm init -y >/dev/null)
(cd .studio/node && npm i --silent hyperframes@0.10.81 rhubarb-lip-sync-wasm@0.1.8 gsap@3.15.0) &
P2=$!
# the voices: a speech model in a Python of its own, because it needs other versions than the 3D tools
[ -x .studio/voice/bin/python ] || "$PY" -m venv .studio/voice
(.studio/voice/bin/pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu && .studio/voice/bin/pip install -q -r tools/requirements-voice.txt) &
P3=$!
get() { # get <Base|VoiceDesign>: resumes if interrupted
  local d=".studio/voice-models/$1" f; mkdir -p "$d/speech_tokenizer"
  for f in config.json generation_config.json merges.txt preprocessor_config.json tokenizer_config.json vocab.json speech_tokenizer/{config,configuration,preprocessor_config}.json speech_tokenizer/model.safetensors model.safetensors; do
    [ -s "$d/$f" ] && continue
    curl -fsSL -C - --retry 8 --retry-delay 10 --retry-all-errors "https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-$1/resolve/main/$f" -o "$d/$f.part" && mv "$d/$f.part" "$d/$f"
  done; }
get Base
# only needed to design the voice of a new persona: tools/setup.sh voice-design
[ "${1:-}" = voice-design ] && get VoiceDesign
wait $P1; wait $P2; wait $P3
# only needed for videos in Urdu: tools/setup.sh urdu
if [ "${1:-}" = urdu ]; then
  [ -x .studio/voice-ur/bin/python ] || "$PY" -m venv .studio/voice-ur
  .studio/voice-ur/bin/pip install -q torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu && .studio/voice-ur/bin/pip install -q -r tools/requirements-voice-ur.txt && .studio/voice-ur/bin/pip install -q --no-deps git+https://github.com/resemble-ai/chatterbox.git@cc812d31d4a9b05452a1b906b086f5417a4cbd4a
  D=.studio/voice-models/chatterbox; mkdir -p $D
  for f in chatterbox/ve.safetensors Chatterbox-Multilingual-hi/{t3_hi.safetensors,s3gen_v3.safetensors,grapheme_mtl_merged_expanded_v1.json}; do
    [ -s "$D/${f##*/}" ] || { curl -fsSL -C - --retry 8 --retry-delay 10 --retry-all-errors "https://huggingface.co/ResembleAI/${f%%/*}/resolve/main/${f##*/}" -o "$D/${f##*/}.part" && mv "$D/${f##*/}.part" "$D/${f##*/}"; }
  done
fi
echo "Studio stack ready in .studio/"
