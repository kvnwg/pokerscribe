#!/bin/bash
# The strangers of README.md, each on its own card tables. F: today's tree, but with the outside bot's usual sizes before the flop.
# G: sizes that nobody else has, before the flop and after it (`third` of ../next_tree/trees.txt).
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
  # The strategy at that round, then stop: the trainer's own last step would first save its whole memory, three times the file, and the disk
  # has no room for it.
  "$BIN/blueprint" train --spec "$L/$1.json" --dir "$L/run-$1" --until $(($4 * 2)) --snapshots "$4" --streamed-export on --every-minutes 600 --report-minutes 2 > "$L/$1.jsonl" 2> "$L/$1.err" &
  local pid=$!
  until grep -qs '"event":"snapshot"' "$L/run-$1/stages.jsonl"; do
    kill -0 $pid 2>/dev/null || { log "train $1 FAILED"; exit 1; }
    sleep 3
  done
  kill -9 $pid; wait $pid 2>/dev/null
  mv "$L/run-$1/strategy-$4.bps" "$L/$1.bps" && rm -r "$L/run-$1"
  log "file $1 ready"
}
MIN="flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged"
cards k60f 60 1319001
train F k60f 1319002 "${UF:-9000000}" "spec:pre_hu=2x+1l,a/4.3x,a/3x,a/a pre_mw=2x+1l,a/4.3x,a/3x,a/a open_sb=2x+1l,a $MIN"
cards k60g 60 1319003
train G k60g 1319004 "${UG:-5000000}" "spec:pre_hu=3x,a/3.75x,a/2.6x,a/a pre_mw=3x,a/3.75x,a/2.6x,a/a open_sb=4x,a flop_hu=0.41,0.62,1.22,a/0.6,a/a turn_hu=0.4,0.87,1.8,a/0.6,a/a river_hu=0.4,0.87,1.8,a/0.6,a/a flop_mw=0.65,a/a/- turn_mw=0.5,a/a/- river_mw=0.5,a/a/- limp=merged"
log finished
