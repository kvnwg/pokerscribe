#!/bin/bash
# The match of STRONG.md. $0, one machine. The same command goes on after a stop.
#   B="FILE.plcp?tables=DIR" LAB="blueprint:FILE?tables=DIR&..." OUT=folder [T=40] bash strong.sh
set -uo pipefail
B=${B:?}; LAB=${LAB:?}; OUT=${OUT:?}; N=200
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd); BIN=${BIN:-$ROOT/engine/target/release}; mkdir -p "$OUT"
ARMS="plcp:$B,council:plcp:$B&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
for first in 0 200 400 600 800 1000; do
  grep -q "^{\"round\": $first," "$OUT/strong.jsonl" 2>/dev/null && continue
  "$BIN/exam" play --seed 1316684 --stream 1 --table "strong:$LAB" --arms "$ARMS" --sessions $N --first $first --hands 300 --keep $N --threads "${T:-40}" \
    > "$OUT/one.json" 2> "$OUT/one.err" || { echo "$(date -u +%H:%M) $first FAILED: $(tail -c 300 "$OUT/one.err")"; exit 1; }
  python3 -c 'import json, sys; print(json.dumps({"round": int(sys.argv[1]), **json.load(open(sys.argv[2]))}))' $first "$OUT/one.json" >> "$OUT/strong.jsonl"
  echo "$(date -u +%H:%M) from $first"
done
echo finished
