#!/bin/bash
# What softer councils win at the three weak kinds, on the same cards. The same command goes on after a stop.
#   FILE=mwi.bps TABLES=k60 OUT=folder BIN=target/release ARMS="words,words,..." [BLOCKS="0 40"] bash cost.sh
set -uo pipefail
T=${T:-4}; mkdir -p "${OUT:?}"; cd "$OUT"; F="${FILE:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"
for first in ${BLOCKS:-0 40}; do seed=1317951; for kind in formula amateur learned; do
  f=cost-$kind-$first.csv; [ -s $f ] || { "${BIN:?}/examples/lab" --file "$F" --arms "${ARMS:?}" --table $kind --tables 1316696 --seed $seed --first $first --sessions 40 --price 60 --threads $T --out cost.part > $f.log 2>&1 \
    && mv cost.part $f && echo "$(date -u +%FT%TZ) $f" >> steps.txt || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 200 $f.log)" >> steps.txt; }
  seed=$((seed + 1))
done; done
