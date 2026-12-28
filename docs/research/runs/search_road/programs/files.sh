#!/bin/bash
# The lab files of ../README.md: today's tree (six-mwi) with today's lab trainer. $0, one free machine with 4 cores. The same command goes on after a stop.
#   L=folder BIN=engine/target/release bash files.sh NAME ...
#     dev    10 card groups, 5 minutes: to try programs on
#     base   60 card groups, 40 minutes: the file that gets search
#     other  60 card groups that sort the cards differently, 40 minutes: the stranger of our own making
# First, once: echo 1 > /proc/sys/vm/overcommit_memory (the trainer asks for 17 GB at once and touches less; ../../next_tree/PLAN.md).
# BIN needs examples/hands_lab: copy ../../trainer_hands/programs/hands_lab.rs to engine/crates/blueprint/examples and build it there.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; mkdir -p "$L"; cd "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
file() { # name, card groups, their seed, training seed, rounds expected, seconds
  [ -s "$1/done" ] || { "$BIN/abstraction-build" build --buckets "$2" --seed "$3" --threads $T --out "$1" > "$1.groups.txt" 2>&1 && date -u > "$1/done"; } || { log "$1: card groups FAILED"; exit 1; }
  log "$1: card groups"
  [ -s "$1.bps" ] && return
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$PWD/$1\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$1.json"
  "$BIN/examples/hands_lab" train "$1.json" 128 "$4" "$5" "$6" 1 "$1-new.bps" > "$1.jsonl" 2> "$1.err" && mv "$1-new-1.bps" "$1.bps" && log "$1: trained" || { log "$1: training FAILED"; exit 1; }
}
# SEEDS="A B C" for a helper machine: the training of base, the training of other, the card groups of other.
read -r S_BASE S_OTHER S_GROUPS <<< "${SEEDS:-1318912 1318913 1318914}"
for n in "$@"; do case $n in
  dev) file dev 10 1 1318911 3845000 300;;
  base) file base 60 1 $S_BASE 30760000 2400;;
  other) file other 60 $S_GROUPS $S_OTHER 30760000 2400;;
esac; done
log "files.sh ended: $*"
