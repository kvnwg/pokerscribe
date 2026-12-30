#!/bin/bash
# The lab files of ../README.md, one after the other: the recipe of ../../stack_sizes/programs/train.sh to the letter, only the house's cut differs. $0, 4 cores.
# A file that is there is kept, so the same command goes on after a stop. hands_lab.rs of ../../trainer_hands/programs is built as an example of the crate blueprint.
#   L=folder BIN=target/release bash train.sh [NAME...]
# plain (never practised with a cut) and cut (practised with K1), and the same again with another seed: plain2, cut2. Strangers on card groups of their own: scut and splain.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; ROUNDS=${ROUNDS:-20000000}; mkdir -p "$L"; cd "$L"
K1=',"rake":{"percent":5.0,"cap_bb":3.0,"no_flop_no_drop":true}'
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
cards() { [ -s "$1/done" ] || { "$BIN/abstraction-build" build --buckets 30 --seed "$2" --threads "$T" --out "$1" > "$1.txt" 2>&1 && date -u > "$1/done" && log "card groups $1"; }; }
train() { # name, the cut's words, card groups, seed, the card groups' seed
  [ -s "$1.bps" ] && return
  cards "$3" "$5"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\"$2,\"abstraction\":\"$PWD/$3\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$1.json"
  ROUNDS_IN_ALL=$ROUNDS "$BIN/examples/hands_lab" train "$1.json" 128 "$4" "$ROUNDS" 20000 1 "$1.bps" > "$1.jsonl" 2> "$1.err" && mv "$1-1.bps" "$1.bps" && log "trained $1: $(tail -1 "$1.jsonl" | cut -c1-200)" || log "$1 FAILED: $(tail -c 300 "$1.err")"
}
for name in ${*:-plain cut scut splain plain2 cut2}; do case $name in
  plain)  train plain  ""    k30  1321181 1;;
  cut)    train cut    "$K1" k30  1321181 1;;
  plain2) train plain2 ""    k30  1321182 1;;
  cut2)   train cut2   "$K1" k30  1321182 1;;
  splain) train splain ""    k30s 1321183 1321184;;
  scut)   train scut   "$K1" k30s 1321183 1321184;;
  *) log "no recipe for $name";;
esac; done
log "train.sh ended"
