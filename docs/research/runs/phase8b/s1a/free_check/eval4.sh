#!/bin/bash
# S1a free check part 4 (declared2.md, "Part 4"): the chosen schedule's mean with zeros counted
# as uniform (f4e4u). Resumable as eval.sh.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/wt7/engine/target/release/blueprint
L=$SP/wt7/engine/target/release/lbr6
W=$(dirname "$(realpath "$0")"); cd "$W"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> eval/steps.jsonl; }
F=$W/files/dense-f4e4u.bps
for seed in 1301905 1301906; do
  [ -f eval/lbr6-fcpa6-var-f4e4u-$seed.json ] && continue
  log "lbr6-fcpa6-var-f4e4u-$seed"
  $L --against "blueprint:$F" --settings fcpa6 --deals 20000 --seed $seed --threads 4 \
     --out eval/lbr6-fcpa6-var-f4e4u-$seed.json --deal-rows eval/lbr6-fcpa6-var-f4e4u-$seed.csv \
     > eval/lbr6-fcpa6-var-f4e4u-$seed.out 2>&1
done
if [ ! -f eval/br6-f4e4u.json ]; then
  log "br6-f4e4u"
  $B respond --strategy "$F" --out files/br6-f4e4u.bps --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > eval/br6-f4e4u.json.tmp 2> eval/br6-f4e4u.err
  mv eval/br6-f4e4u.json.tmp eval/br6-f4e4u.json; rm -f files/br6-f4e4u.bps
fi
log done4
