#!/bin/bash
# The paper estimate of PAPER.md. $0.   L=lab folder BIN=programs OUT=folder T=4 bash paper.sh "TABLE KIND SPOTS"...
# KIND is river2, turn2, flop2 or river3 (pots of three, the repaired search). A result that is there is kept.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; mkdir -p "$OUT"
S="search6:$L/M1.bps?tables=$L/k10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&map=1&cache=64&blind=0.2"
for x in "$@"; do
  set -- $x; f="$OUT/$1-$2.json"; [ -s "$f" ] && continue
  case $2 in
    river2) how="&multi=off&streets=river";; turn2) how="&multi=off&streets=turn+river";; flop2) how="&multi=off";;
    river3) how="&streets=river&multi=average&miters=6976/33984/32768&mmin=4096&mcache=32&mfocus=on&mkeys=bucket";;
  esac
  "$BIN/search" quality --agent "$S$how" --checks a --kinds "$2" --spots "$3" --table "$1" --seeds 1317336,1317336,1317336 --threads "$T" --out "$f" > "$OUT/$1-$2.md" 2> "$OUT/$1-$2.err"
  echo "$(date -u +%T) $1 $2 done"
done
