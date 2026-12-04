#!/bin/bash
# (b)'s budgets at lab scale: Mark 4 (search6 on the purified lab R0, read=never-all-in) timed
# one decision at a time on one thread by `search table-latency`, on a set of six-max decisions
# recorded with six lab R0 seats (seed 900, never a seed of the S1b runs). The guard is set far
# out (60 s) so that every decision is the searcher's own and its time is the solve's.
# Usage: calib.sh TAG 'OPTIONS'   (OPTIONS after search6:FILE?read=never-all-in, e.g. &multi=average&miters=4096/4096/4096)
set -euo pipefail
C=$(dirname "$(realpath "$0")")
L=$(dirname "$C")
T=/root/abstraction/k10
P=$L/lab_r0.bps
S=$L/bin/search
BPN="blueprint:$P?read=never-all-in"
DEALS=${DEALS:-300}
if [ ! -f "$C/set901.json" ]; then
  "$S" table-latency record --agents "$BPN,$BPN,$BPN,$BPN,$BPN,$BPN" --deals "$DEALS" --seed 901 \
    --stack 100 --tables "$T" --out "$C/set901.json" 2> "$C/set901.err"
fi
TAG=$1
NAME="search6:$P?read=never-all-in${2:-}"
S0=$(date +%s)
"$S" table-latency run --agent "$NAME" --fallback "$BPN" --sets "$C/set901.json" --tables "$T" \
  --threads 1 --deadline-ms 60000 --margin-ms 1000 --condition lab1 \
  --out "$C/$TAG.json" --ms-out "$C/$TAG.ms.json" 2> "$C/$TAG.err"
echo "{\"tag\":\"$TAG\",\"name\":\"$NAME\",\"wall_seconds\":$(( $(date +%s) - S0 ))}" >> "$C/runs.jsonl"
