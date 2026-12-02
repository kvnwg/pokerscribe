#!/bin/bash
# S1a's lab measurements ($0, this container: 4 cores, 15 GB). Six-lean, six players, 100bb,
# k10 tables: the full six-lean tree with 10 buckets after the flop (75.5M information sets,
# 160.4M slots), trained with the index and with Pluribus's memory layout to the same
# iteration, one after the other.
#
#   bash docs/research/runs/phase8b/s1a/lab.sh BLUEPRINT TABLES N WORK
#
# Writes WORK/{index,dense}/ (the runs), WORK/lab.jsonl (every line below) and prints it.
set -euo pipefail
B=$(realpath "$1"); T=$(realpath "$2"); N=$3; W=$4
HERE=$(dirname "$(realpath "$0")")
mkdir -p "$W"; rm -rf "$W/index" "$W/dense"
python3 "$HERE/specs.py" "$T" "$N" "$W" > /dev/null
LOG="$W/lab.jsonl"; : > "$LOG"
"$B" size --players 6 --stack 100 --menu six-lean --buckets 10 >> "$LOG"
for kind in index dense; do
  # Two sessions: to N/2, then a resume to N (the resume's load is measured too).
  "$B" train --spec "$W/$kind.json" --dir "$W/$kind" --until $((N / 2)) | sed "s/^{/{\"kind\":\"$kind\",/" >> "$LOG"
  "$B" train --spec "$W/$kind.json" --dir "$W/$kind" --until "$N" | sed "s/^{/{\"kind\":\"$kind\",/" >> "$LOG"
  cat "$W/$kind/log.jsonl" | sed "s/^{/{\"kind\":\"$kind\",\"session\":true,/" >> "$LOG"
  echo "{\"kind\":\"$kind\",\"checkpoint_bytes\":$(stat -c %s "$W/$kind/checkpoint.ckpt"),\"run_dir_bytes\":$(du -sb "$W/$kind" | cut -f1)}" >> "$LOG"
  # The export from the checkpoint alone, as off the machine.
  "$B" export --spec "$W/$kind.json" --checkpoint "$W/$kind/checkpoint.ckpt" \
      --out "$W/$kind/exported.bps" | sed "s/^{/{\"kind\":\"$kind\",/" >> "$LOG"
done
# The files: the export from the checkpoint is the trainer's; index and dense the same
# preflop, different after the flop (what differs is counted).
python3 "$HERE/compare_files.py" "$W" "$N" | tee -a "$LOG"
cat "$LOG"
