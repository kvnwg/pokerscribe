#!/usr/bin/env bash
# Builds the engine part the play table needs, and nothing else: the Python module pokerscribe_engine.
# It builds in a temporary folder and removes it afterwards. Run it again after an update of PokerScribe.
set -euo pipefail
cd "$(dirname "$0")/../.."
. tools/play/common.sh

[ -x .venv/bin/python ] || ./setup_mac.sh
# 2: what the table needs of it (ENGINE in app/play/game.py). An older one is built again without being asked.
if .venv/bin/python -c 'import pokerscribe_engine as p; assert p.PLAY_TABLE >= 3' 2>/dev/null && [ "${1:-}" != "--again" ]; then
  echo "The engine part is there already. To build it again: ./tools/play/setup_engine.sh --again"
  exit 0
fi
need_rust
need_disk 1 "$HOME"
building_folder

echo "Building the engine part. This takes a few minutes; nothing else has to be done."
.venv/bin/python -m pip install --quiet --force-reinstall --no-deps ./engine/crates/py
.venv/bin/python -c 'import pokerscribe_engine as p; assert p.PLAY_TABLE >= 3'
echo
echo "Done. Start the table with:  ./run_mac.sh --play"
