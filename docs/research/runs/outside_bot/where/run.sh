#!/bin/bash
# The tables of ../WHERE.md. $0 on a machine that is there already; needs both files in memory (mapped) and 4 threads or more.
#   LEAD=/build/examples/borrow_lead OURS=/x/file.bps TABLES=/x/card-tables B="plcp:/x/B?tables=/x/buckets-200" SEED=1318167 OUT=/a/folder bash run.sh
# PARTS parts of DEALS deals (4 of 500,000). A part whose lines are there is skipped, so the same command goes on after a stop.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"; DEALS=${DEALS:-500000}; PARTS=${PARTS:-4}; T=${T:-$(nproc)}
for ((p = 0; p < PARTS; p++)); do
  for at in other ours sized; do
    f=$OUT/$at-$p.jsonl; [ -s "$f" ] && continue
    "$LEAD" --ours "$OURS" --tables "$TABLES" --other "$B" --versions "$(python3 -I "$HERE/read.py" versions $at)" --at $at \
      --deals "$DEALS" --first $((p * DEALS)) --seed "$SEED" --threads "$T" > "$f.part"
    mv "$f.part" "$f"; echo "$(date -u +%FT%TZ) part $p, table $at" >> "$OUT/steps.txt"
  done
done
python3 -I "$HERE/read.py" read "$OUT" > "$OUT/reading.txt"
