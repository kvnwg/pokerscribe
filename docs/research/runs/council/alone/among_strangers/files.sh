#!/bin/bash
# files.sh WORK: the three lab files of README.md, by the recipe and the seeds of ../../mixed/files.sh (`THIRD=1`), without the two strangers that aren't needed and with the strangers first. $0, 4 cores, about 90 minutes.
set -uo pipefail
W=${1:?}; ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); B=$ROOT/engine/target/release; TREES=$ROOT/docs/research/runs/shared_tree; mkdir -p "$W/bin"
log() { echo "$(date -u +%FT%TZ) $*" >> "$W/log"; }
for x in abstraction-build examples/practise; do [ -x "$W/bin/${x##*/}" ] || cp "$B/$x" "$W/bin/"; done
cards() { [ -s "$W/$1/done" ] && return; "$W/bin/abstraction-build" build --buckets "$2" --seed "$3" --threads 4 --out "$W/$1" > "$W/$1.txt" 2>&1 && echo 1 > "$W/$1/done" || { log "CARDS $1 FAILED"; exit 1; }; log "cards $1"; }
train() { # name, tree, card groups, seed, rounds expected, seconds
  [ -s "$W/$1.bps" ] && return
  python3 "$TREES/spec.py" "$2" "$W/$3" "$TREES/trees.txt" 4 > "$W/$1.json"
  "$W/bin/practise" "$W/$1.json" "$4" GTDR 0 "$5" 0 "$6" "$W/$1" > "$W/$1-train.txt" 2>&1 && mv "$W/$1-time.bps" "$W/$1.bps" || { log "TRAINING $1 FAILED"; exit 1; }; log "trained $1"; }
cards k10t 10 1320573; cards k40t 40 1320564; cards k60 60 1
train stranger4 third k40t 1320575 2000000 240
train stranger3 third k10t 1320574 20000000 900
train ours five k60 1320561 30000000 3600
log "all three there"
