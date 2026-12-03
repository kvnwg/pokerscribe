#!/bin/bash
# Step 3's IW run at -30,000 on the lab (savings_declared.md, section 4): the A/B's W spec with the
# line one decade higher, 64M on the 4 cores, alone, then BR6 with the A/B's settings. The same
# blueprint binary as the A/B's P and W (built 3 Dec 02:06 from claude/s1a-pruning-ab). Each step
# is skipped if its result is there, so it can be run again after a stop (training resumes).
#
#   bash run.sh BLUEPRINT WORK [ONE]
set -euo pipefail
B=$(realpath "$1"); W=$(realpath "$2"); ONE=${3:-}; HERE=$(dirname "$(realpath "$0")")
mkdir -p "$W/eval"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$W/steps.jsonl"; }
if [ ! -f "$W/w30k/strategy-64000000.bps" ]; then
  log train-w30k
  "$B" train --spec "$HERE/pruning_w30k.json" --dir "$W/w30k" --until 64000000 \
    | sed 's/^{/{"run":"w30k",/' >> "$W/train.jsonl"
  [ -n "$ONE" ] && exit 0
fi
if [ ! -f "$W/eval/br6-w30k.json" ]; then
  log br6-w30k
  "$B" respond --strategy "$W/w30k/strategy-64000000.bps" --out "$W/br6-w30k.bps" \
     --iterations 256000000 --threads 4 --seed 1301907 --value-hands 1000000 --value-seed 1301908 \
     > "$W/eval/br6-w30k.json.tmp" 2> "$W/eval/br6-w30k.err"
  mv "$W/eval/br6-w30k.json.tmp" "$W/eval/br6-w30k.json"; rm -f "$W/br6-w30k.bps"
fi
log done
