#!/bin/bash
# Test 2 of README.md: the council beside the plain file among five strangers, on the same cards. The same command goes on after a stop.
#   FILE=mwi.bps TABLES=k60 LEAN=lean.bps SMALL="small.bps?tables=k10" OUT=folder BIN=engine/target/release bash strong.sh
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); T=${T:-4}; mkdir -p "${OUT:?}"; cd "$OUT"; R='read=never-all-in+near-all-in&map=1'
COUNCIL=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["options"])' "$ROOT/docs/research/runs/exam/outside/council-pays-first.json") || exit 1
for first in 0 150 300 450; do for who in lean small; do
  f=strong-$who-$first.csv; [ -s $f ] && continue
  if [ $who = lean ]; then at="${LEAN:?}?tables=${TABLES:?}&$R" seed=1317787; else at="${SMALL:?}&$R" seed=1317788; fi
  "${BIN:?}/examples/lab" --file "${FILE:?}?tables=$TABLES&$R" --arms "$COUNCIL" --table "file:$at" --seed $seed --first $first --sessions 150 --price 60 --threads $T --out strong.part > $f.log 2>&1 \
    && mv strong.part $f && echo "$(date -u +%FT%TZ) $f" >> steps.txt || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 200 $f.log)" >> steps.txt
done; done
echo "$(date -u +%FT%TZ) test 2 ended" >> steps.txt
