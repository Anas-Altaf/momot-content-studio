#!/usr/bin/env bash
# Make the things a film shows, before its scenes, and put them on one sheet to look at. usage: assets.sh <episode_dir> [--again <name> ...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; exec "$ROOT/.studio/py/bin/python" -P "$ROOT/engine/motion/assets.py" "$@"
