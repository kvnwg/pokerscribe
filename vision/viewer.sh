#!/usr/bin/env bash
# Open the reader test window: a picture or a frame of a recording on the left, what the reader
# recognized (with confidence and errors) on the right. Offline; reads files only.
#
#     ./vision/viewer.sh [picture-or-recording] [--truth truth.json]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  echo "PokerScribe isn't set up yet: running setup_mac.sh (a few minutes the first time)."
  "$ROOT/setup_mac.sh"
fi
export PYTHONPATH="$ROOT:$HERE"
exec "$ROOT/.venv/bin/python" -m pokerscribe_vision view "${@:-$ROOT/app/assets/demo/demo_flop.png}"
