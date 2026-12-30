#!/bin/bash
# The small files for the job in miniature and for the ruler's proof: a file of our tree on 10 card groups (B), a stranger on other groups (S), as ../thinker/lab.sh makes them but smaller and with this
# exam's own seeds, and a small mend for B. No leaf tables: today's thinking works its values out on the spot. $0, about 25 minutes on 4 cores. The same command goes on after a stop.
#   L=~/braver-lab bash docs/research/runs/exam/braver/lab.sh
set -uo pipefail
L=${L:?}; T=${T:-4}; mkdir -p "$L"
H=$(cd "$(dirname "$0")" && pwd); BIN=$(cd "$H/../../../../../engine" && pwd)/target/release
[ -n "${BUILT:-}" ] || (cd "$BIN/../.." && cargo build --release -p abstraction -p blueprint && cargo build --release -p search --example patch_make && cargo build --release -p exam --example forks) || exit 1
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
cards() { # folder, seed
  [ -s "$L/$1/flop.abs" ] || { log "card tables $1"; "$BIN/abstraction-build" build --buckets 10 --seed "$2" --river-feature equity --turn-histogram equity --out "$L/$1" > "$L/$1.txt" 2>&1 || { log "card tables FAILED"; exit 1; }; }
}
train() { # name, card tables, seed, rounds
  [ -s "$L/$1.bps" ] && return
  log "train $1"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[20000,800000],\"dense\":{},\"every_hand\":true}}" > "$L/$1.json"
  "$BIN/blueprint" train --spec "$L/$1.json" --dir "$L/run-$1" --until "$4" --threads "$T" --every-minutes 30 --report-minutes 5 > "$L/$1.jsonl" 2> "$L/$1.err" || { log "train $1 FAILED"; exit 1; }
  mv "$(ls -t "$L/run-$1"/strategy*.bps | head -1)" "$L/$1.bps" && rm -r "$L/run-$1"
}
cards k10 1318961; cards k10s 1318962
train B k10 1320535 "${UB:-3000000}"
train S k10s 1320536 "${US:-1500000}"
# Answers to raises of sizes that our tree doesn't have, as big.sh (../../preflop_search) makes the real mend, learned for two minutes.
MENU="spec:pre_hu=4x+1l,6x+1l,9x+1l,a/4.5x,7x,a/4.5x,a/a pre_mw=4x+1l,6x+1l,9x+1l,a/4.5x,7x,a/4.5x,a/a open_sb=4x+1l,6x+1l,9x+1l,a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged"
[ -s "$L/mend.patch" ] || { log "the mend"; "$BIN/examples/patch_make" --file "blueprint:$L/B.bps?tables=$L/k10&read=never-all-in+near-all-in&map=1" --foreign "$MENU" --ours six-mwi --seed 1320538 --threads "$T" --least 100 --lone 0.67 \
  --minutes "${MEND_MINUTES:-2}" --report 1 --out "$L/mend.part" > "$L/mend.txt" 2>&1 && mv "$L/mend.part" "$L/mend.patch"; } || { log "the mend FAILED"; tail -n 2 "$L/mend.txt"; exit 1; }
python3 "$H/braver.py" lab "$L" && log "ready"
