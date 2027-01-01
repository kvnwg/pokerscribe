#!/bin/bash
# Three more cheap files for README.md, "Which files?": cousins.sh WORK, after near.sh WORK. 4 cores, 11 GB of memory, 10 GB of disk, two and a half hours.
# `older`: the bet sizes of big-tree (mwi-s), our file's own cards, 35 minutes like stranger A. `twin`: our file's bet sizes, again other cards, an hour like `near`. `coarse`: our bet sizes, 12 card groups, half an hour.
set -euo pipefail
W=${1:?}; T=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)/docs/research/runs/shared_tree
practise() { # name, tree, cards, seed, rounds expected, seconds
  [ ! -s "$W/$1.bps" ] || return 0
  python3 "$T/spec.py" "$2" "$W/$3" "$T/trees.txt" 4 > "$W/$1.json"
  "$W/bin/practise" "$W/$1.json" "$4" GTDR 0 "$5" 0 "$6" "$W/$1" > "$W/$1-train.txt" 2>&1
  mv "$W/$1-time.bps" "$W/$1.bps"; rm "$W/$1-time.marks"; echo "$(date -u +%T) $1 $(tail -1 "$W/$1-train.txt")"
}
practise older mwi-s k60 1321884 18000000 "${SECONDS_OLDER:-2100}"
[ -s "$W/k60r/done" ] || { "$W/bin/abstraction-build" build --buckets 60 --seed 1321882 --threads 4 --out "$W/k60r" > "$W/k60r.txt" 2>&1; echo 1 > "$W/k60r/done"; }
practise twin five k60r 1321883 30000000 "${SECONDS_TWIN:-3600}"
[ -s "$W/k12/done" ] || { "$W/bin/abstraction-build" build --buckets 12 --seed 1321886 --threads 4 --out "$W/k12" > "$W/k12.txt" 2>&1; echo 1 > "$W/k12/done"; }
practise coarse five k12 1321887 30000000 "${SECONDS_COARSE:-1800}"
