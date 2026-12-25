#!/bin/bash
# "Which foreign sizes?" in ../WHERE.md. After run.sh, with the same LEAD, OURS, TABLES, B, SEED, OUT, DEALS, PARTS and T: the same deals.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT/places"; DEALS=${DEALS:-500000}; PARTS=${PARTS:-4}; T=${T:-$(nproc)}
for at in $(python3 -I "$HERE/read.py" tables); do
  f=$OUT/places/${at//:/-}.jsonl; [ -s "$f" ] && continue
  "$LEAD" --ours "$OURS" --tables "$TABLES" --other "$B" --versions "$(python3 -I "$HERE/read.py" versions "$at" places)" --at "$at" \
    --deals $((PARTS * DEALS)) --seed "$SEED" --threads "$T" > "$f.part"
  mv "$f.part" "$f"; echo "$(date -u +%FT%TZ) places, table $at" >> "$OUT/steps.txt"
done
python3 -I "$HERE/read.py" places "$OUT" > "$OUT/reading-places.txt"
