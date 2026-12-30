#!/bin/bash
# The lab files of README.md, one after the other: one recipe, only the stack differs. $0, 4 cores and 15 GB. A file that is there is kept, so the same command goes on after a stop.
#   L=folder BIN=target/release bash train.sh [NAME...]
# Ours: o100, o100b (another seed), o50, o75, o150, o200 on card groups k30, and o200long with twice the rounds. Strangers: s100, s50, s75, s150, s200 on card groups of their own, k30s.
# The 200-blind tree reserves more memory than the machine has and touches a third of it: echo 1 > /proc/sys/vm/overcommit_memory first.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; ROUNDS=${ROUNDS:-20000000}; cd "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
cards() { [ -s "$1/done" ] || { "$BIN/abstraction-build" build --buckets 30 --seed "$2" --threads "$T" --out "$1" > "$1.txt" 2>&1 && date -u > "$1/done" && log "card groups $1"; }; }
train() { # name, blinds, card groups, seed
  [ -s "$1.bps" ] && return
  cards "$3" "$5"
  echo "{\"players\":6,\"stack_bb\":$2,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$PWD/$3\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$1.json"
  ROUNDS_IN_ALL=$ROUNDS "$BIN/examples/hands_lab" train "$1.json" 128 "$4" "$ROUNDS" 20000 1 "$1.bps" > "$1.jsonl" 2> "$1.err" && mv "$1-1.bps" "$1.bps" && log "trained $1: $(tail -1 "$1.jsonl" | cut -c1-200)" || log "$1 FAILED: $(tail -c 300 "$1.err")"
}
for name in ${*:-o100 s100 s50 o50 s200 o200 o100b}; do case $name in
  o100)  train o100  100 k30  1320741 1;;
  o100b) train o100b 100 k30  1320742 1;;
  o50)   train o50    50 k30  1320743 1;;
  o200)  train o200  200 k30  1320744 1;;
  s100)  train s100  100 k30s 1320745 1320748;;
  s50)   train s50    50 k30s 1320746 1320748;;
  s200)  train s200  200 k30s 1320747 1320748;;
  o75)   train o75    75 k30  1320749 1;;
  s75)   train s75    75 k30s 1320750 1320748;;
  o150)  train o150  150 k30  1320766 1;;
  s150)  train s150  150 k30s 1320767 1320748;;
  o200long) ROUNDS=40000000 train o200long 200 k30 1320770 1;;     # twice the rounds: is o200 the weaker file?
  *) log "no recipe for $name";;
esac; done
log "train.sh ended"
