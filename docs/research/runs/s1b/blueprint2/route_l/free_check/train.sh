#!/bin/bash
# One lab training of Route L's free check (PLAN.md section 8): specs/RUN.json trained in
# doublings, a strategy file at every stage from 16M, so a restart loses at most the stage under
# way (the trainer also checkpoints every 15 minutes inside a stage). Resident memory every 30 s.
# The crossover's train.sh (PR #240) with this folder's paths.
#
#   bash train.sh RUN UNTIL      # RUN Vlm or C; UNTIL 1024000000
#
# Big files go to $FC/runs/RUN (outside the repository). The trainer's lines (each stage's
# seconds, speed and peak memory), the memory samples and each strategy file's sha256 (taken as
# soon as it is written, before any reading) go to results/RUN/. A stage whose strategy file
# exists is skipped; a stage stopped part way resumes from the trainer's last checkpoint.
set -euo pipefail
RUN=$1
UNTIL=$2
FC=${FC:-/root/fc}
W=$(dirname "$(realpath "$0")")
BIN=$FC/bin/blueprint
DIR=$FC/runs/$RUN
OUT=$W/results/$RUN
mkdir -p "$OUT" "$DIR"
for until in 16000000 32000000 64000000 128000000 256000000 512000000 1024000000; do
  [ "$until" -le "$UNTIL" ] || break
  [ -f "$DIR/strategy-$until.bps" ] && continue
  echo "{\"run\":\"$RUN\",\"start\":$until,\"at\":\"$(date -u +%FT%TZ)\",\"host\":\"$(hostname)\"}" >> "$OUT/train.jsonl"
  "$BIN" train --spec "$W/specs/$RUN.json" --dir "$DIR" --until "$until" --every-minutes 15 >> "$OUT/train.jsonl" &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$OUT/mem.jsonl"
    sleep 30
  done
  wait "$pid"
  sha=$(sha256sum "$DIR/strategy-$until.bps" | cut -c1-64)
  ck=$(sha256sum "$DIR/checkpoint.ckpt" | cut -c1-64)
  echo "{\"run\":\"$RUN\",\"done\":$until,\"at\":\"$(date -u +%FT%TZ)\",\"sha256\":\"$sha\",\"checkpoint_sha256\":\"$ck\"}" >> "$OUT/train.jsonl"
done
echo "{\"run\":\"$RUN\",\"train\":\"to $UNTIL done\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/train.jsonl"
