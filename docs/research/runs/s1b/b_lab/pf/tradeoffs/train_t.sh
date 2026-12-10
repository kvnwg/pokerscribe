#!/bin/bash
# lab_t: a sibling training of lab_n's spec (../../../p_lab/spec.json: six-lean, 100bb, k10,
# dense with the full average, no pruning, training seed 1, 4 threads), 64M iterations in
# stages at 16M, 32M and 64M as lab_n's. For the trade-off measurement if lab_n's files stay out
# of reach (PREREG.md, Amendment 1). Two 4-thread trainings of one spec differ, so lab_t is
# another draw of the same training, not lab_n. Resident memory every 30 s into mem.jsonl.
#   train_t.sh BLUEPRINT_BINARY OUT_DIR
set -euo pipefail
BIN=$1
OUT=$2
W=$(dirname "$(realpath "$0")")
D=/root/pft/lab_t
mkdir -p "$OUT" "$D"
for until in 16000000 32000000 64000000; do
  [ -f "$D/strategy-$until.bps" ] && continue
  echo "{\"start\":$until,\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/train.jsonl"
  "$BIN" train --spec "$W/../../../p_lab/spec.json" --dir "$D" --until "$until" >> "$OUT/train.jsonl" &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$OUT/mem.jsonl"
    sleep 30
  done
  wait "$pid"
done
sha256sum "$D/strategy-64000000.bps" | tee -a "$OUT/lab_t.sha256"
echo "{\"train\":\"done\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/train.jsonl"
