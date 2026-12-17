#!/bin/bash
# The free check's two lab trainings in one container, one after the other (four cores: two at
# once would not finish sooner). Vlm first, so that search on the merged base (item (v)) can be
# built as early as possible. Idempotent: run again after a container restart.
#
#   setsid nohup bash train_both.sh > /root/fc/train_both.log 2>&1 < /dev/null &
set -euo pipefail
W=$(dirname "$(realpath "$0")")
FC=${FC:-/root/fc}
for run in Vlm C; do
  bash "$W/train.sh" "$run" 1024000000 > "$FC/train-$run.log" 2>&1
done
echo "train_both done"
