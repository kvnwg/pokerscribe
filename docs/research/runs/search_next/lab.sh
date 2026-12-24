#!/bin/bash
# The lab files of PLAN.md: card tables with 10 groups, then two trainings of six-mwi and search's leaf tables for each. $0.
#   L=folder BIN=engine/target/release T=4 bash lab.sh
# A file that is there is kept, so the same command goes on after a stop. FILES="1" makes one file, S1 and S2 are the match's
# strangers (MATCH.md): the same tree on other card tables, without leaf tables.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; T=${T:-4}; U=${U:-24000000}; mkdir -p "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
cards() { # folder, seed
  [ -s "$L/$1/flop.abs" ] || { log "card tables $1"; "$BIN/abstraction-build" build --buckets 10 --seed "$2" --river-feature equity --turn-histogram equity --out "$L/$1" > "$L/$1.txt" 2>&1 || { log "card tables FAILED"; exit 1; }; }
}
for i in ${FILES:-1 2}; do
  case $i in S*) k=k10s; cards $k 1317284; seed=$((1317285+${i#S}-1));; *) k=k10; cards $k 1317283; seed=$((1317281+i-1));; esac
  if [ ! -s "$L/M$i.bps" ]; then
    log "train $i"
    echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"abstraction\":\"$L/$k\",\"training\":{\"seed\":$seed,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[20000,800000],\"dense\":{},\"every_hand\":true}}" > "$L/mwi$i.json"
    "$BIN/blueprint" train --spec "$L/mwi$i.json" --dir "$L/run$i" --until "$U" --threads "$T" --every-minutes 30 --report-minutes 5 > "$L/train$i.jsonl" 2> "$L/train$i.err" || { log "train $i FAILED"; exit 1; }
    mv "$(ls -t "$L/run$i"/strategy*.bps | head -1)" "$L/M$i.bps" && rm -r "$L/run$i"
  fi
  case $i in S*) ;; *) [ -s "$L/M$i.bps.leaf" ] || { log "leaf tables $i"; "$BIN/search" leaf --strategy "$L/M$i.bps" --tables "$L/$k" --deals 20000 --lanes 16 --threads "$T" --seed $((1317287+i-1)) > "$L/leaf$i.json" 2> "$L/leaf$i.err" || { log "leaf tables $i FAILED"; exit 1; }; };; esac
  log "file $i ready"
done
