#!/bin/bash
# The lab file of the P check: S1b's training configuration at lab scale (six-lean, 100bb, k10,
# the cloud trainer's settings scaled by 1/16 as E1's bank and the full-average check, the dense
# layout with the full average, and no pruning: Kevin, 3 Dec 2026). 64M iterations on 4 threads,
# stages at 16M, 32M and 64M. Resident memory every 30 s into mem.jsonl.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
W=$(dirname "$(realpath "$0")")
mkdir -p "$W/results"
for until in 16000000 32000000 64000000; do
  [ -f "$S/runs/lab/strategy-$until.bps" ] && continue
  echo "{\"start\":$until,\"at\":\"$(date -u +%FT%TZ)\"}" >> "$W/results/train.jsonl"
  "$S/bin/blueprint" train --spec "$W/spec.json" --dir "$S/runs/lab" --until "$until" >> "$W/results/train.jsonl" &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$W/results/mem.jsonl"
    sleep 30
  done
  wait "$pid"
done
echo "{\"train\":\"done\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$W/results/train.jsonl"
