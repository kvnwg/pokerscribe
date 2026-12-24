#!/bin/bash
# The paper estimate of PAPER.md. $0.   L=lab folder BIN=programs OUT=folder T=4 bash paper.sh [TABLE...]
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; mkdir -p "$OUT"
S="search6:$L/M1.bps?tables=$L/k10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&map=1&cache=64&blind=0.2&multi=off"
for t in "${@:-copies}"; do for x in "river2 400 &from=river" "flop2 200 " "turn2 80 &from=turn"; do
  set -- $x; f="$OUT/$t-$1.json"; [ -s "$f" ] && continue
  "$BIN/search" quality --agent "$S${3:-}" --checks a --kinds "$1" --spots "$2" --table "$t" --seeds 1317336,1317336,1317336 --threads "$T" --out "$f" > "$OUT/$t-$1.md" 2> "$OUT/$t-$1.err"
  echo "$(date -u +%T) $t $1 done"
done; done
