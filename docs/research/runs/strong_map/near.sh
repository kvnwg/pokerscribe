#!/bin/bash
# The near relative of README.md ("Where two files agree"): near.sh WORK, after ../council/mixed/files.sh WORK. Our lab file's own tree, 60 other card groups, an hour of practice. 4 cores, 11 GB of memory.
set -euo pipefail
W=${1:?}; T=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)/docs/research/runs/shared_tree
[ -s "$W/k60n/done" ] || { "$W/bin/abstraction-build" build --buckets 60 --seed 1321880 --threads 4 --out "$W/k60n" > "$W/k60n.txt" 2>&1; echo 1 > "$W/k60n/done"; }
[ ! -s "$W/near.bps" ] || exit 0
python3 "$T/spec.py" five "$W/k60n" "$T/trees.txt" 4 > "$W/near.json"
"$W/bin/practise" "$W/near.json" 1321881 GTDR 0 30000000 0 "${SECONDS_OF_PRACTICE:-3600}" "$W/near" > "$W/near-train.txt" 2>&1
mv "$W/near-time.bps" "$W/near.bps"
