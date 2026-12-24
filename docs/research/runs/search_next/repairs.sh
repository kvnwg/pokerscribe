#!/bin/bash
# The readings of the four repairs (PLAN.md, step 6.2) on one lab file. File 1 chooses, file 2 confirms. $0.
#   L=folder of lab.sh BIN=engine/target/release I=1|2 OUT=folder T=4 bash repairs.sh PART...
# Parts: river (repair 1), blind (repair 2 and the limps of repair 3), grow (its second idea), turn (repair 4), page (the whole page of $AGENTS).
# A part that has its .json is kept. The seeds are the plan's: 1317303 on for file 1, 1317309 on for file 2.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; I=${I:-1}; T=${T:-4}; mkdir -p "$OUT"
F="$L/M$I.bps"; P="search6:$F?read=never-all-in+near-all-in&iters=400/300/1000&min=32&map=1&multi=average&mmin=4096&mcache=32&mfocus=on&mkeys=bucket"
river() { echo "$P&miters=6976/33984/$1${2:-}"; }
[ "$I" = 1 ] && seeds=(1317303 1317304 1317305 1317306) || seeds=(1317309 1317310 1317311 1317312)
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
run() { # name, command, its options
  # A run another copy of this script is at has a folder "$n.busy" (remove it after a kill).
  local n="$1-$I"; shift; [ -s "$OUT/$n.json" ] && return; mkdir "$OUT/$n.busy" 2>/dev/null || return 0; log "$n"
  "$BIN/search" "$@" --tables "$L/k10" --threads "$T" --out "$OUT/$n.json" > "$OUT/$n.md" 2> "$OUT/$n.err" || log "$n FAILED"
  rmdir "$OUT/$n.busy"
}
each() { # part, options, settings
  local part=$1 options=$2 t=$T s name; shift 2; T=1
  for s in "$@"; do
    while [ "$(jobs -rp | wc -l)" -ge "$t" ]; do wait -n; done
    case $part in river) name=$(river "$s");; *) name=$(river 4096 "$([ "$s" = 0 ] || echo "&blind=$s")");; esac
    run "$part-${s//:/_}" quality $options --agent "$name" &
  done
  wait; T=$t
}
for part in "$@"; do case $part in
  # Repair 1: the same spots for every number of iterations. One process each: together their solves don't fit in 16 GB.
  river) each river "--checks a --kinds river3 --seeds ${seeds[0]},0,0" ${ITERS:-4096 32768 65536 131072 200000};;
  # Repair 2: the river's own iterations don't touch what is known at its start, so the smallest number does. One process a share,
  # T at a time, on the same hands: repairs_read.py pairs them. "0" is the searcher without a share.
  blind) each blind "--checks b --seeds 0,${seeds[1]},0" 0 ${SHARES:-0.05 0.1 0.2 0.3 0.5};;
  # Repair 2's second idea: two sessions a table, every hand looked at.
  grow) each grow "--checks b --seeds 0,${seeds[3]},0 --hands 9999/9999/9999 --deals 600" 0 ${GROWS:-grow:0.1:10 grow:0.1:30 grow:0.3:10 grow:0.3:30};;
  # Repair 4: on turns of three, to the end of the hand or cut at the river card.
  turn) run turn turn-judge --agent "$(river 4096)" --seed "${seeds[2]}" ${TURN:-};;
  # The whole page, on the page's own seeds, so that a repair is compared on the same spots.
  page) run "page-${NAME:?}" quality --agent "${AGENTS:?}";;
  *) echo "no part is called $part"; exit 1;;
esac; done
