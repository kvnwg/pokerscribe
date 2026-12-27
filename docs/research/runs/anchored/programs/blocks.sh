#!/bin/bash
# The weak tables again (../README.md, "The weak tables again"): B on the river against today's best bot, both under the council, every hand worth at most five. $0, 4 cores.
#   source files.sh first (BIG_FILE, L), then: FORKS=... OUT=folder bash blocks.sh 0 1 2 ...      a block that is there isn't played again
# Block I, 0 to 37: formula 30,000 + 8 I (8 sessions), amateur 10,000 + 16 I (16), learned 20,000 + 4 I (4). About 17 minutes on 4 cores.
# FORKS: built from this branch's engine (cargo build --release -p exam --example forks); it needs --open and --share. UNTIL="12:10": no block is begun after that time (UTC).
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export HANDS=300 WHOLE=10 PAIRS=100 OPEN=1 SHARE=1 ARMS="river d"
for i in "$@"; do
  [ -n "${UNTIL:-}" ] && [[ $(date -u +%H:%M) > $UNTIL ]] && break
  [ "$i" -ge 0 ] && [ "$i" -le 37 ] || { echo "there is no block $i"; exit 1; }
  bash "$here/every.sh" formula:1319477:$((30000 + 8 * i)):8 amateur:1319477:$((10000 + 16 * i)):16 learned:1319477:$((20000 + 4 * i)):4 || exit 1
done
