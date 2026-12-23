#!/bin/bash
# AUDIT scratch, $0, never merged. Run in the container of a practice arm, from the repository's root.
# Practice against players learned from recorded hands (odd files), judged against players learned from
# other hands (even files), against the simulator's tables, and among the plain file.
#   bash X/audit_scratch/x19/run.sh X "P10 Cpeople"
set -uo pipefail
X=$1; ARMS=$2; W=${W:-/root/pop}; OUT=$PWD/scratch/pop/results/X19; mkdir -p "$OUT"; T=${THREADS:-4}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
log "build ($ARMS)"
cp "$X/audit_scratch/x17/population.rs" engine/crates/abstract_game/src/population.rs
python3 "$X/audit_scratch/x19/port19.py" engine/crates/abstract_game/src/population.rs engine/crates/abstract_game/src/table_game.rs "$X/audit_scratch/x18/learned.rs.txt" || { log "PORT FAILED"; exit 2; }
(cd engine && cargo build --release -p blueprint --bins) > "$W/build19.log" 2>&1 || { log "BUILD FAILED"; exit 2; }
for x in x16 x18; do (cd "$X/audit_scratch/$x" && cargo build --release) > "$W/build-$x.log" 2>&1 || { log "$x BUILD FAILED"; exit 2; }; done
BIN=engine/target/release; E=$W/E/strategy-22000000.bps; P=$X/audit_scratch/x18/pops
arm() { # name rho iterations
  [ -f "$OUT/$1.done" ] && return
  log "train $1 (rho $2, $3)"
  POP_RHO=$2 POP_SAME=0 POP_KIND="people:$P/small-odd.bin,$P/big-odd.bin" POP_SEAT=0 "$BIN/blueprint" train --spec "$W/spec.json" --dir "$W/$1" --until "$3" --every-minutes 90 > "$OUT/train-$1.jsonl" 2> "$W/train-$1.err" || { log "TRAIN FAILED $1"; return; }
  head -3 "$W/train-$1.err" >> "$OUT/steps.txt"
  rm -f "$W/$1/checkpoint.ckpt"; V=$W/$1/strategy-$3.bps
  log "read $1"
  for b in small-even big-even; do "$X/audit_scratch/x18/target/release/x18" --versus yes --bp "$V,$E" --tables "$W/k10" --bots "$P/$b.bin" --hands 400000 --seed 8100 --threads "$T"; done > "$OUT/$1-people.txt" 2>> "$W/versus.err"
  cat "$OUT/$1-people.txt"
  "$BIN/blueprint" table-match --strategies "$E?read=never-all-in+near-all-in,$V?read=never-all-in+near-all-in" --tables "$W/k10" --deals 100000 --seed 7700300 --threads "$T" --aivat off --map on > "$OUT/$1-among-E.json" 2>> "$W/match.err"
  "$X/audit_scratch/x16/target/release/x16" --pair yes --bp "$V" --opp "$E" --tables "$W/k10" --hands 100000 --seed 4100 --threads "$T" > "$OUT/$1-pair.txt" 2>> "$W/pair.err"
  touch "$OUT/$1.done"; log "$1 done"; cat "$OUT/$1-pair.txt"
}
for a in $ARMS; do case $a in P10) arm P10 0.10 17000000;; P25) arm P25 0.25 13000000;; P50) arm P50 0.50 9000000;; Cpeople) arm Cpeople 1.0 9000000;; esac; done
log "all done ($ARMS)"
