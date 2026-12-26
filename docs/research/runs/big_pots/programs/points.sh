#!/bin/bash
# Points 1 and 2 of ../README.md on big-tree itself, by `search quality`. $0, 4 cores. From the repository's root:
#   L=folder of the files  bash docs/research/runs/big_pots/programs/points.sh PART ...
#   rows SEED N[,N...]            point 1: 400 decisions in big pots
#   spots KIND TABLE SEED N[,N...]   point 2: KIND river3 or river4, TABLE stations or copies, 120 spots
# N: rounds of a river solve in a big pot; several are read on the same spots. PASSES: how long the judge learns. A part that is there is kept.
set -uo pipefail
L=${L:?}; T=${T:-4}; BIN=${BIN:-$PWD/engine/target/release}; OUT=${OUT:-$L/points}; mkdir -p "$OUT"
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
names() { for n in ${1//,/ }; do printf '%s' "${s:-}search6:$BIG_FILE?tables=$L/k200&read=never-all-in+near-all-in&map=1&streets=river&blind=0.2&cache=64&multi=average&miters=6976/33984/$n&mmin=4096&mkeys=bucket&mcache=16"; s=,; done; }
play() { # name, options
  local f=$OUT/$1; shift
  [ -s "$f.json" ] && return
  echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$OUT/steps.txt"
  "$BIN/search" quality --threads "$T" "$@" --out "$f.new" > "$f.md" 2> "$f.err" && mv "$f.new" "$f.json" && rm -f "$f.err" || { echo "$(date -u +%FT%TZ) $(basename "$f") FAILED: $(tail -c 300 "$f.err")" | tee -a "$OUT/steps.txt"; exit 1; }
}
case $1 in
  rows) play "rows-$2" --agent "$(names "$3")" --checks c --decisions "${DECISIONS:-400}" --seeds "0,0,$2";;
  spots) play "$2-$3-$4" --agent "$(names "$5")" --checks a --kinds "$2" --table "$3" --spots "${SPOTS:-120}" --passes "${PASSES:-512}" --seeds "$4,0,0";;
  *) echo "rows or spots"; exit 1;;
esac
echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
