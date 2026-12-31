#!/bin/bash
# The five lab files of ../README.md: files.sh WORK. $0, 4 cores, 11 GB of memory, about 2 hours and 45 minutes. Goes on where it stopped. The recipes are ../../council/mixed/files.sh's.
# $BIN: a folder with abstraction-build, practise and patch_make (cargo build --release -p abstraction; cargo build --release -p council --example practise; -p search --example patch_make).
set -uo pipefail
W=${1:?}; ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); T=$ROOT/docs/research/runs/shared_tree; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/log"; }
cards() { # name, card groups, their seed
  [ -s "$W/$1/done" ] || { "$BIN/abstraction-build" build --buckets "$2" --seed "$3" --threads 4 --out "$W/$1" > "$W/$1.txt" 2>&1 && echo 1 > "$W/$1/done" && log "cards $1"; } || { log "CARDS $1 FAILED"; exit 1; }
}
train() { # name, tree, card groups, seed, rounds expected, seconds
  [ ! -s "$W/$1.bps" ] || return 0
  python3 "$T/spec.py" "$2" "$W/$3" "$T/trees.txt" 4 > "$W/$1.json"
  "$BIN/practise" "$W/$1.json" "$4" GTDR 0 "$5" 0 "$6" "$W/$1" > "$W/$1-train.txt" 2>&1 && mv "$W/$1-time.bps" "$W/$1.bps" && log "trained $1" || { log "TRAINING $1 FAILED"; exit 1; }
}
cards k40t 40 1320564; train B third k40t 1320575 2000000 240
cards k40u 40 1322203; train B2 third k40u 1322204 2000000 240
cards k60s 60 1317628; train A mwi-s k60s 1320562 18000000 2100
cards k60u 60 1322201; train A2 mwi-s k60u 1322202 18000000 2100
cards k60 60 1; train ours five k60 1320561 30000000 3600
[ -s "$W/mend.patch" ] || { M='spec:pre_hu=4x+1l,6x+1l,9x+1l,a/4.5x,7x,a/4.5x,a/a pre_mw=4x+1l,6x+1l,9x+1l,a/4.5x,7x,a/4.5x,a/a open_sb=4x+1l,6x+1l,9x+1l,a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged'
  "$BIN/patch_make" --file "blueprint:$W/ours.bps?tables=$W/k60&map=1" --foreign "$M" --ours "spec:$(sed -n 's/^five spr13 //p' "$T/trees.txt")" --seed 1322205 --threads 4 --least 100 --lone 0.67 --minutes 3 --report 1 --out "$W/mend.new" > "$W/mend.txt" 2>&1 && mv "$W/mend.new" "$W/mend.patch" && log "the mend" || { log "THE MEND FAILED"; exit 1; }; }
log "all"
