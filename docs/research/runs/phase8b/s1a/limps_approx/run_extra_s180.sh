#!/bin/bash
# The extra after P2 (experiments.md, "S1a: cheap approximate limp handling", "Extra"): S180 against
# S64 (original and twin) and M180 against S64 (original) on P2's deals, 1,301,311 to 1,301,317.
# Descriptive, no decision rule. Waits for run_stage1.sh's "done"; each step is skipped when its
# output is there.
#
#   SP=<scratchpad> bash run_extra_s180.sh
set -euo pipefail
SP=${SP:?set SP to the scratchpad}
LAB=$SP/lab; PY=$SP/venv/bin/python; OUT=$SP/s1a
D=$(cd "$(dirname "$0")" && pwd)
TABLES=mixed,stations,nits,tags,lags,maniacs,fish247
S64=$LAB/S/strategy-64000000.bps; S180=$LAB/S/strategy-180000000.bps; M180=$LAB/M/strategy-180000000.bps
mkdir -p $OUT/x
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
until grep -q '"step":"done"' $OUT/steps.jsonl; do sleep 60; done
run() { local o=$1; shift; [ -f $o ] && return; log "x/$(basename $o .json)"
  $PY $D/approx_tables.py "$1" "$2" --tables $TABLES --hands 20004 "${@:3}" --jobs 4 --out $o.tmp > $o.out 2>&1
  mv $o.tmp $o; }
run $OUT/x/S180_S64.json "blueprint:$S180" "blueprint:$S64" --seed 1301311
run $OUT/x/S180_S64_twin.json "blueprint:$S180" "blueprint:$S64" --seed 1301311 --twin fold
run $OUT/x/M180_S64.json "blueprint:$M180" "blueprint:$S64" --seed 1301311
log x/done
