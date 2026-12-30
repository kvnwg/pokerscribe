#!/bin/bash
# The lab files of README.md, one after the other: one recipe, only the number of players differs. $0, 4 cores and 15 GB. A file that is there is kept, so the same command goes on after a stop.
#   L=folder BIN=folder of abstraction-build and examples/hands_lab bash train.sh [NAME...]
# The recipe is that of ../../stack_sizes/programs/train.sh at 100 blinds, with `players` as the only difference.
# Ours: o6 (our bot today), o5, o4, o3 on card groups k30; o6b, o3b: the same with another seed. e5, e3: with ROUNDS set, only as much practice as o6 had with that many players. Strangers: s5, s4, s3 on card groups of their own, k30s. o2, s2: two players.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; ROUNDS=${ROUNDS:-20000000}; mkdir -p "$L"; cd "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
cards() { [ -s "$1/done" ] || { "$BIN/abstraction-build" build --buckets 30 --seed "$2" --threads "$T" --out "$1" > "$1.txt" 2>&1 && date -u > "$1/done" && log "card groups $1"; }; }
train() { # name, players, card groups, seed, seed of the card groups
  [ -s "$1.bps" ] && return
  cards "$3" "$5"
  echo "{\"players\":$2,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$PWD/$3\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$1.json"
  ROUNDS_IN_ALL=$ROUNDS "$BIN/examples/hands_lab" train "$1.json" 128 "$4" "$ROUNDS" 20000 1 "$1.bps" > "$1.jsonl" 2> "$1.err" && mv "$1-1.bps" "$1.bps" && log "trained $1: $(tail -1 "$1.jsonl" | cut -c1-200)" || log "$1 FAILED: $(tail -c 300 "$1.err")"
}
for name in ${*:-o6 s5 o5 s3 o3 o6b s4 o4}; do case $name in
  o6)  train o6  6 k30  1320881 1;;
  o5)  train o5  5 k30  1320882 1;;
  o3)  train o3  3 k30  1320883 1;;
  o6b) train o6b 6 k30  1320884 1;;
  o3b) train o3b 3 k30  1320894 1;;
  s5)  train s5  5 k30s 1320885 1320893;;
  s3)  train s3  3 k30s 1320886 1320893;;
  o4)  train o4  4 k30  1320887 1;;
  s4)  train s4  4 k30s 1320888 1320893;;
  e3)  train e3  3 k30  1320891 1;; # with ROUNDS=20000000 times the chance that the first three fold for o6 (chair_look folded)
  e5)  train e5  5 k30  1320892 1;; # the same for the first one
  o2)  train o2  2 k30  1320889 1;;
  s2)  train s2  2 k30s 1320890 1320893;;
  *) log "no recipe for $name";;
esac; done
log "train.sh ended"
