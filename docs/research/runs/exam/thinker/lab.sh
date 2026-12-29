#!/bin/bash
# The lab files of README.md: the tree of our best bot (six-mwi) on card tables with 10 groups. A base file B with search's leaf tables, and a stranger S on
# other card tables. $0, one free container. A file that is there is kept, so the same command goes on after a stop.
#   L=folder BIN=engine/target/release T=4 bash lab.sh
# SB, SL, SS: other seeds for B, its leaf tables and S (another training of the same recipe). WITHOUT_S=1: no stranger. WITHOUT_B=1: only the stranger.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; mkdir -p "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
cards() { # folder, seed
  [ -s "$L/$1/flop.abs" ] || { log "card tables $1"; "$BIN/abstraction-build" build --buckets 10 --seed "$2" --river-feature equity --turn-histogram equity --out "$L/$1" > "$L/$1.txt" 2>&1 || { log "card tables FAILED"; exit 1; }; }
}
train() { # name, card tables, seed, iterations
  [ -s "$L/$1.bps" ] && return
  log "train $1"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[20000,800000],\"dense\":{},\"every_hand\":true}}" > "$L/$1.json"
  "$BIN/blueprint" train --spec "$L/$1.json" --dir "$L/run-$1" --until "$4" --threads "$T" --every-minutes 30 --report-minutes 5 > "$L/$1.jsonl" 2> "$L/$1.err" || { log "train $1 FAILED"; exit 1; }
  mv "$(ls -t "$L/run-$1"/strategy*.bps | head -1)" "$L/$1.bps" && rm -r "$L/run-$1"
  log "file $1 ready"
}
cards k10 1318961; cards k10s 1318962
[ -n "${WITHOUT_B:-}" ] || train B k10 "${SB:-1318963}" "${UB:-24000000}"
[ -n "${WITHOUT_B:-}" ] || [ -s "$L/B.bps.leaf" ] || { log "leaf tables"; "$BIN/search" leaf --strategy "$L/B.bps" --tables "$L/k10" --deals 20000 --lanes 16 --threads "$T" --seed "${SL:-1318965}" > "$L/leaf.json" 2> "$L/leaf.err" || { log "leaf tables FAILED"; exit 1; }; }
[ -n "${WITHOUT_S:-}" ] || train S k10s "${SS:-1318964}" "${US:-12000000}"
log finished
