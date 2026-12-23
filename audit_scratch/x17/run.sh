#!/bin/bash
# AUDIT scratch, $0, never merged. Run in the container of the T50 arm, from the repository's root.
# 1. The ceiling: a specialist trained only against players matched to real hands. How much more than
#    our plain file could anyone win from them, inside our cards and bets?
# 2. Practice against broad random players of that form (10% and 25% of the hands): does it carry over
#    to the simulator's bots, which it never meets?      bash X/audit_scratch/x17/run.sh X
set -uo pipefail
X=$1; W=${W:-/root/pop}; OUT=$PWD/scratch/pop/results/X17; mkdir -p "$OUT"; T=${THREADS:-4}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
cp "$X/audit_scratch/x17/population.rs" engine/crates/abstract_game/src/population.rs
log build
(cd engine && cargo build --release -p blueprint --bins) > "$W/build17.log" 2>&1 || { log "BUILD FAILED"; exit 2; }
(cd "$X/audit_scratch/x16" && cargo build --release) > "$W/build16.log" 2>&1 || { log "X16 BUILD FAILED"; exit 2; }
BIN=engine/target/release; E=$W/E/strategy-22000000.bps
arm() { # name kind rho same iterations hands
  [ -f "$OUT/$1.done" ] && return
  log "train $1 ($2, rho $3, same $4, $5)"
  POP_RHO=$3 POP_SAME=$4 POP_KIND=$2 POP_SEAT=0 "$BIN/blueprint" train --spec "$W/spec.json" --dir "$W/$1" --until "$5" --every-minutes 90 > "$OUT/train-$1.jsonl" 2> "$W/train-$1.err" || { log "TRAIN FAILED $1"; return; }
  rm -f "$W/$1/checkpoint.ckpt"; V=$W/$1/strategy-$5.bps
  log "read $1"
  "$X/audit_scratch/x16/target/release/x16" --pair yes --bp "$V" --opp "$E" --tables "$W/k10" --hands "$6" --seed 4100 --threads "$T" > "$OUT/$1-pair.txt" 2> "$W/pair.err"
  "$BIN/blueprint" table-match --strategies "$E?read=never-all-in+near-all-in,$V?read=never-all-in+near-all-in" --tables "$W/k10" --deals 100000 --seed 7700300 --threads "$T" --aivat off --map on > "$OUT/$1-among-E.json" 2>> "$W/match.err"
  touch "$OUT/$1.done"; log "$1 done"; cat "$OUT/$1-pair.txt"
}
arm W10 wildrec 0.10 0.5 17000000 300000
arm Cavg hqa 1.0 1.0 10000000 150000
arm Cfive hq0+hq1+hq2+hq3+hq4 1.0 0.0 10000000 150000
arm W25 wildrec 0.25 0.5 13000000 300000
log "all done"
