#!/bin/bash
# S1b step 3(b): the lab R0's training configuration (../p_lab/spec.json) on the two menus with
# the preflop candidates, six-lean-reraises then six-lean-opens. 64M iterations each on 4
# threads, stages at 16M, 32M and 64M, as the lab R0. Resumable: a stage whose file exists is
# skipped, and a stopped stage goes on from the run's checkpoint. Resident memory every 30 s
# into results/mem.jsonl. The binary: built from this folder's commit (results/binaries_sha256.txt).
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
W=$(dirname "$(realpath "$0")")
mkdir -p "$W/results"
for menu in reraises opens; do
  for until in 16000000 32000000 64000000; do
    [ -f "$S/runs/pre-$menu/strategy-$until.bps" ] && continue
    echo "{\"menu\":\"$menu\",\"start\":$until,\"at\":\"$(date -u +%FT%TZ)\"}" >> "$W/results/train.jsonl"
    "$S/bin-pre/blueprint" train --spec "$W/spec_$menu.json" --dir "$S/runs/pre-$menu" --until "$until" >> "$W/results/train.jsonl" &
    pid=$!
    while kill -0 "$pid" 2>/dev/null; do
      rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
      hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
      [ -n "$rss" ] && echo "{\"menu\":\"$menu\",\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$W/results/mem.jsonl"
      sleep 30
    done
    wait "$pid"
  done
  echo "{\"menu\":\"$menu\",\"train\":\"done\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$W/results/train.jsonl"
done
