#!/usr/bin/env bash
# Make a film in a pair of languages, <spoken>-<screen>. usage: pair.sh <episode_dir> <en-en|ur-en|ur-ur|en-ur> [format] [voice|look|draft|render|finish] [seconds for look]
# "voice" records the spoken language once; every pair that speaks it then shares the recording. See docs/LANGUAGES.md
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; PY="$ROOT/.studio/py/bin/python"; F="${3:-landscape}"; STEP="${4:-render}"
if [ "$STEP" = voice ]; then exec "$PY" "$ROOT/engine/speak.py" "$("$PY" "$ROOT/engine/pair.py" "$1" "${2%%-*}" voice)"; fi
D="$("$PY" "$ROOT/engine/pair.py" "$1" "$2")"
if [ "$STEP" = look ]; then exec "$ROOT/tools/look.sh" "$D" "$5" "$F" ${6:-}; fi
exec "$ROOT/tools/make.sh" "$D" "$F" "$STEP"
