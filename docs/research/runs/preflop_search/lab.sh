#!/bin/bash
# The stranger of ../README.md: today's tree, but with the outside bot's usual sizes before the flop, on its own card tables.
#   L=folder BIN=target/release bash lab.sh        a file that is there is kept, so the same command goes on after a stop
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; mkdir -p "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
cards() { # folder, groups, seed
  [ -s "$L/$1/flop.abs" ] || { log "card tables $1"; "$BIN/abstraction-build" build --buckets "$2" --seed "$3" --threads "$T" --out "$L/$1" > "$L/$1.txt" 2>&1 || { log "card tables $1 FAILED"; exit 1; }; }
}
train() { # name, card tables, seed, rounds, menu
  [ -s "$L/$1.bps" ] && return
  log "train $1"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"$5\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[20000,800000],\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128}}" > "$L/$1.json"
  "$BIN/blueprint" train --spec "$L/$1.json" --dir "$L/run-$1" --until "$4" --threads "$T" --every-minutes 600 --report-minutes 2 > "$L/$1.jsonl" 2> "$L/$1.err" || { log "train $1 FAILED"; exit 1; }
  mv "$(ls -t "$L/run-$1"/strategy*.bps | head -1)" "$L/$1.bps" && rm -r "$L/run-$1"
  log "file $1 ready"
}
MIN="flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged"
cards k60f 60 1319001
train F k60f 1319002 "${UF:-14000000}" "spec:pre_hu=2x+1l,a/4.3x,a/3x,a/a pre_mw=2x+1l,a/4.3x,a/3x,a/a open_sb=2x+1l,a $MIN"
log finished
