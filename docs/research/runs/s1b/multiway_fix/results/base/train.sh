#!/bin/bash
# The base for the multiway fix's check: Vlm's spec (crossover Vlm_a, the free check's seed
# 1,302,939, k10, 4 threads) trained here in doublings to UNTIL. The free check's train.sh with
# this container's paths.
set -euo pipefail
UNTIL=$1
BIN=/root/mw/bin/blueprint-main
DIR=/root/mw/runs/V128
OUT=/root/mw/results
for until in 16000000 32000000 64000000 128000000 256000000; do
  [ "$until" -le "$UNTIL" ] || break
  [ -f "$DIR/strategy-$until.bps" ] && continue
  echo "{\"run\":\"V128\",\"start\":$until,\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/train.jsonl"
  "$BIN" train --spec /root/mw/specs/V128.json --dir "$DIR" --until "$until" --every-minutes 15 >> "$OUT/train.jsonl" &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$OUT/mem.jsonl"
    sleep 30
  done
  wait "$pid"
  sha=$(sha256sum "$DIR/strategy-$until.bps" | cut -c1-64)
  echo "{\"run\":\"V128\",\"done\":$until,\"at\":\"$(date -u +%FT%TZ)\",\"sha256\":\"$sha\"}" >> "$OUT/train.jsonl"
done
echo "{\"run\":\"V128\",\"train\":\"to $UNTIL done\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/train.jsonl"
