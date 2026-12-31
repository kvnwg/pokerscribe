#!/bin/bash
# Step 3 of ../README.md on the lab files, in small pieces. Goes on after a stop. ROUNDS=6 WEAK=8 ARMS=soft look.sh soft: the third form's own look.
set -uo pipefail; cd "$(dirname "$0")" || exit 1
export LAB=$HOME/three SPEC=$HOME/lab/G.bps BIN=$HOME/three/bin3 T=${T:-4}; O=$HOME/gears/${1:-look}; mkdir -p "$O"
play() { local f=$O/$1-$2.jsonl; [ -s "$f" ] && return; python3 gears.py play "$1" "$2" "$3" > "$f.new" 2> "$f.err" && mv "$f.new" "$f" && rm "$f.err" && echo "$(date -u +%T) $1 $2"; }
for r in $(seq 0 $((${ROUNDS:-12} - 1))); do
  for t in other spec; do play $t $((20 * r)) 20; done
  for t in formula amateur learned; do play $t $((${WEAK:-4} * r)) ${WEAK:-4}; done
done
echo "$(date -u +%T) all"
