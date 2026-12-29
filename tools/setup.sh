#!/usr/bin/env bash
# Installs the free, local studio stack into .studio/ (not committed). Safe to run again.
# Needs: Linux x86_64, Python 3.13, Node 22, ffmpeg.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .studio/kokoro .studio/node
PY=$(command -v python3.13 || command -v python3)
"$PY" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 13))' || { echo "Python 3.13 is needed. Found: $("$PY" --version)"; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is needed. Please install it first."; exit 1; }
command -v node >/dev/null || { echo "Node 22 is needed. Please install it first."; exit 1; }
[ -x .studio/py/bin/python ] || "$PY" -m venv .studio/py
.studio/py/bin/pip install -q -r tools/requirements.txt &
P1=$!
[ -f .studio/node/package.json ] || (cd .studio/node && npm init -y >/dev/null)
(cd .studio/node && npm i --silent hyperframes@0.10.81 rhubarb-lip-sync-wasm@0.1.8) &
P2=$!
H=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
get() { [ -s ".studio/kokoro/$2" ] || { curl -fsSL -o ".studio/kokoro/$2.part" "$H/$1" && mv ".studio/kokoro/$2.part" ".studio/kokoro/$2"; }; }
get onnx/model.onnx model.onnx
# every voice a persona uses
for v in $("$PY" -c "import json,glob;print(*sorted({json.load(open(f))['voice']['id'] for f in glob.glob('characters/*/character.json')}))"); do get "voices/$v.bin" "$v.bin"; done
wait $P1; wait $P2
echo "Studio stack ready in .studio/"
