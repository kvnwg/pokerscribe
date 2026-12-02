#!/bin/bash
# D's readings, declared.md's condition (b), after train.sh: BR6 with the free check's settings,
# then LBR6-wide-T on I's deals. Each result is skipped if already there.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/s1a_fa/bin/blueprint
L=$SP/s1a_fa/bin/lbr6
W=$(dirname "$(realpath "$0")"); cd "$W"; mkdir -p eval files
until grep -q '"all":"done"' train.jsonl 2>/dev/null; do sleep 20; done
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> eval/steps.jsonl; }
D=$W/dense/strategy-64000000.bps
if [ ! -f eval/br6-D.json ]; then
  log br6-D
  $B respond --strategy "$D" --out files/br6-D.bps --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > eval/br6-D.json.tmp 2> eval/br6-D.err
  mv eval/br6-D.json.tmp eval/br6-D.json; rm -f files/br6-D.bps
fi
if [ ! -f eval/lbr6-widet-D-1301909.json ]; then
  log lbr6-widet-D
  $L --against "blueprint:$D" --settings wide-t --deals 3000 --seed 1301909 --threads 4 \
     --out eval/lbr6-widet-D-1301909.json --deal-rows eval/lbr6-widet-D-1301909.csv \
     > eval/lbr6-widet-D-1301909.out 2>&1
fi
log done
