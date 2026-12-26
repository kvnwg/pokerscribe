#!/bin/bash
# What the yardstick's tests need on a free machine with 4 cores. $0. The same command goes on after a stop.
#   L=folder BIN=engine/target/release bash lab.sh
# Makes in L: dev.bps, a small file to try programs on (today's tree, 10 card groups, 5 minutes of training, seed 1,319,121),
# and k200, the 200 card groups big-tree's file is played with (about 10 minutes).
# BIN needs examples/hands_lab: copy ../../trainer_hands/programs/hands_lab.rs to engine/crates/blueprint/examples and build it there.
# First, once: echo 1 > /proc/sys/vm/overcommit_memory (the trainer asks for 17 GB at once and touches less).
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; mkdir -p "$L"; cd "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
[ -s dev/done ] || { "$BIN/abstraction-build" build --buckets 10 --seed 1 --threads $T --out dev > dev.groups.txt 2>&1 && date -u > dev/done && log "dev: card groups"; } || exit 1
if [ ! -s dev.bps ]; then
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$PWD/dev\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > dev.json
  "$BIN/examples/hands_lab" train dev.json 128 1319121 3845000 300 1 dev-new.bps > dev.jsonl 2> dev.err && mv dev-new-1.bps dev.bps && log "dev: trained" || { log "dev: training FAILED"; exit 1; }
fi
[ -s k200/done ] || { "$BIN/abstraction-build" build --out k200 --buckets 200 --threads $T > k200.groups.txt 2>&1 && date -u > k200/done && log "k200: card groups"; } || exit 1
log "lab.sh ended"
