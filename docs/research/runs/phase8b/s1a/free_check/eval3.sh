#!/bin/bash
# S1a free check part 3 (declared2.md, "Part 3"): the chosen schedule f4e4's remaining readings,
# after eval.sh. Resumable as eval.sh.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/wt7/engine/target/release/blueprint
L=$SP/wt7/engine/target/release/lbr6
PY=$SP/venv/bin/python
W=$(dirname "$(realpath "$0")"); cd "$W"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> eval/steps.jsonl; }
I=$W/index/strategy-64000000.bps
F=$W/files/dense-f4e4.bps
TABLES=(mixed stations nits tags lags maniacs fish247)
for k in 0 1 2 3 4 5 6; do
  t=${TABLES[$k]}; s=$((1301910 + k))
  [ -f eval/tables-f4e4-$t.json ] && continue
  log "tables-f4e4-$t"
  (cd $SP/wt11 && $PY tools/compare.py "blueprint:$F" 6000 --base "blueprint:$I" --tables $t --seed $s \
     --jobs 4 --save "$W/eval/tables-f4e4-$t.json" > "$W/eval/tables-f4e4-$t.out" 2>&1)
done
if [ ! -f eval/br6-f4e4.json ]; then
  log "br6-f4e4"
  $B respond --strategy "$F" --out files/br6-f4e4.bps --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > eval/br6-f4e4.json.tmp 2> eval/br6-f4e4.err
  mv eval/br6-f4e4.json.tmp eval/br6-f4e4.json; rm -f files/br6-f4e4.bps
fi
if [ ! -f eval/lbr6-widet-f4e4-1301909.json ]; then
  log "lbr6-widet-f4e4-1301909"
  $L --against "blueprint:$F" --settings wide-t --deals 3000 --seed 1301909 --threads 4 \
     --out eval/lbr6-widet-f4e4-1301909.json --deal-rows eval/lbr6-widet-f4e4-1301909.csv \
     > eval/lbr6-widet-f4e4-1301909.out 2>&1
fi
log done3
