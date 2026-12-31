#!/bin/bash
# The coarse adviser: near.sh's recipe, the tree of `five`, but only 12 card groups of its own (seed 1,322,181) and an hour of practice (seed 1,322,182). 4 cores, 11 GB of memory at the most.
# It is asked beside `near` because a coarse opponent (`small`) is where two fine files of ours were wrong together (kit/RESULTS.md).
set -euo pipefail
W=${1:?}; T=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)/docs/research/runs/shared_tree
[ -s "$W/k12c/done" ] || { "$W/bin/abstraction-build" build --buckets 12 --seed 1322181 --threads 4 --out "$W/k12c" > "$W/k12c.txt" 2>&1; echo 1 > "$W/k12c/done"; }
[ ! -s "$W/coarse.bps" ] || exit 0
python3 "$T/spec.py" five "$W/k12c" "$T/trees.txt" 4 > "$W/coarse.json"
"$W/bin/practise" "$W/coarse.json" 1322182 GTDR 0 30000000 0 "${SECONDS_OF_PRACTICE:-3600}" "$W/coarse" > "$W/coarse-train.txt" 2>&1
mv "$W/coarse-time.bps" "$W/coarse.bps"
