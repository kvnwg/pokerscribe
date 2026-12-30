#!/bin/bash
# The free check's files (README.md), one after the other, with the program that a paid training runs. $0, 4 cores, 15 GB of memory, 30 GB of disk. The same command goes on after a stop.
#   L=folder BIN=target/release K60S=the strangers' card groups bash train.sh [NAME ...]
# free50: `five`'s tree with 50 blinds, 90 card groups, as much practice a place as `five` had. mwi50, odd50: the strangers, other trees on other card groups (k60s).
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; cd "$L" || exit 1
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
FIVE='spec:pre_hu=2.5x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a pre_mw=2.5x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a open_sb=3x+1.5l,a flop_hu=0.33,0.5,0.75,1,1.5,a/0.75,a/a turn_hu=0.5,1,1.5,a/0.75,a/a river_hu=0.5,1,1.5,a/0.75,a/a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged'
ODD='spec:pre_hu=3x,a/3.75x,a/2.6x,a/a pre_mw=3x,a/3.75x,a/2.6x,a/a open_sb=4x,a flop_hu=0.41,0.62,1.22,a/0.6,a/a turn_hu=0.4,0.87,1.8,a/0.6,a/a river_hu=0.4,0.87,1.8,a/0.6,a/a flop_mw=0.65,a/a/- turn_mw=0.5,a/a/- river_mw=0.5,a/a/-'
train() { # name, menu, more words of the spec, card groups, seed, rounds, the rounds of the files before the last one
  [ -s "$1.bps" ] && return
  local step=$(($6 * 8 / 25 / 40)); mkdir -p "$1"        # the discounts end after the same share of the training as `five`'s: 0.318
  echo "{\"spec\":{\"players\":6,\"stack_bb\":50,\"menu\":\"$2\",\"abstraction\":\"$4\",\"training\":{\"seed\":$5,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[$step,$((40 * step))],\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128}$3},\"until\":$6,\"strategies\":{\"at\":[$7]},\"every_minutes\":60,\"report_minutes\":5,\"streamed_export\":true,\"stage_prefix\":\"$1\",\"written_first\":true}" > "$1.json"
  local more=; [ ! -s "$1/checkpoint.ckpt" ] || more=--resume
  log "train $1 $more"
  "$BIN/trainer" --config "$1.json" --checkpoint-dir "$1" $more >> "$1.jsonl" 2>> "$1.err" || { log "$1 STOPPED: $(tail -c 300 "$1.err")"; exit 1; }
  for f in "$1/$1"-*.bps; do "$BIN/trainer" small make "$f" "$(basename "$f")" >> "$1.small.txt" && "$BIN/trainer" small check "$f" "$(basename "$f")" >> "$1.small.txt" || { log "$1: the small form FAILED"; exit 1; }; done
  mv "$1-$6.bps" "$1.bps" && rm -r "${1:?}/checkpoint.ckpt" "$1"/*.bps; log "trained $1"
}
for name in ${*:-free50 mwi50 odd50}; do case $name in
  free50) train free50 "$FIVE" ',"share":"spr13"' "$L/k90" 1320783 161000000 40250000,80500000;;
  mwi50)  train mwi50 six-mwi ',"limp":"merged"' "${K60S:?}" 1320784 30000000 15000000;;
  odd50)  train odd50 "$ODD" '' "${K60S:?}" 1320787 30000000 15000000;;
  *) log "no recipe for $name";;
esac; done
log "train.sh ended"
