#!/bin/bash
# The pruning A/B (declared.md): P then W, each to 64M on the 4 cores, then BR6 on each.
# Each step is skipped if its result is there, so it can be run again after the container's
# 2-hour limit on a background command stops it (a stopped training resumes from its last save).
# With ONE as the third argument it stops after one step, so each step gets its own command.
#
#   bash run.sh BLUEPRINT WORK [ONE]
set -euo pipefail
B=$(realpath "$1"); W=$(realpath "$2"); ONE=${3:-}; HERE=$(dirname "$(realpath "$0")")
mkdir -p "$W/eval"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$W/steps.jsonl"; }
for run in p w; do
  if [ ! -f "$W/$run/strategy-64000000.bps" ]; then
    log "train-$run"
    "$B" train --spec "$HERE/pruning_$run.json" --dir "$W/$run" --until 64000000 \
      | sed "s/^{/{\"run\":\"$run\",/" >> "$W/train.jsonl"
    [ -n "$ONE" ] && exit 0
  fi
done
for run in p w; do
  [ -f "$W/eval/br6-$run.json" ] && continue
  log "br6-$run"
  "$B" respond --strategy "$W/$run/strategy-64000000.bps" --out "$W/br6-$run.bps" \
     --iterations 256000000 --threads 4 --seed 1301907 --value-hands 1000000 --value-seed 1301908 \
     > "$W/eval/br6-$run.json.tmp" 2> "$W/eval/br6-$run.err"
  mv "$W/eval/br6-$run.json.tmp" "$W/eval/br6-$run.json"; rm -f "$W/br6-$run.bps"
  [ -n "$ONE" ] && exit 0
done
log done
