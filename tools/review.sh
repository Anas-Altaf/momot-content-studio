#!/usr/bin/env bash
# Let the machine look at a film for the mistakes it can see. usage: review.sh <episode_dir> [format]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; PY="$ROOT/.studio/py/bin/python"; "$PY" "$ROOT/engine/motion/build.py" "$1" "${2:-landscape}" >/dev/null; exec "$PY" -P "$ROOT/engine/motion/review.py" "$1" "${2:-landscape}"
