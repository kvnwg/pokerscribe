#!/bin/bash
# After look 1 of FINER_FIVE.md: does the attacker fcpa6 win more from the winning row (ARM) than from 200 groups? One more pair of trainings beside ../next_tree/finer_attack/, $0, 4 cores.
#   W=<finer_five.sh's folder> SET=1 SEED=<the set's training seed> SEARCH=<the lab's search> TRAINER=<its trainer> STRANGERS=<folder of lean-1.bps> K60=<its card tables> bash finer_fcpa6.sh
# A file that is still there from the set isn't trained again. The rows go to $W/fcpa6, bb/100 a seat, the same deals for every file.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); W=${W:?}; SET=${SET:?}; SEED=${SEED:?}; ARM=${ARM:-flopturn}; T=4; F="$W/files"; K="$W/tables"; O="$W/fcpa6"; DEALS=${DEALS:-100000}; mkdir -p "$O"
R="read=never-all-in+near-all-in&map=1"; LEAN="blueprint:${STRANGERS:?}/lean-1.bps?tables=${K60:?}&$R"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$O/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
for a in k200 $ARM; do
  [ -s "$F/$a-$SET-late.bps" ] && [ -s "$F/$a-$SET-early.bps" ] && continue; [ -s "$O/fcpa6-$a-$SET-early.csv" ] && continue
  log "train $a, set $SET"; python3 -I "$D/spec.py" small "$K/$a" "$W/small.txt" $T > "$F/$a.json"
  "${TRAINER:?}" "$F/$a.json" "$SEED" GR 0 20000000 "early=7000000,late=20000000" 0 "$F/$a-$SET" > "$O/train-$a.jsonl" 2> "$O/train.err" && [ -s "$F/$a-$SET-late.bps" ] || stop "train $a" "$O/train.err"
done
for when in late early; do for a in k200 $ARM; do
  [ -s "$O/fcpa6-$a-$SET-$when.csv" ] && continue
  "${SEARCH:?}" lbr6 --against "blueprint:$F/$a-$SET-$when.bps?tables=$K/$a&$R" --play "$LEAN" --settings fcpa6 --deals $DEALS --seed 1319839 --players 6 --threads $T --out "$O/report.json" --deal-rows "$O/rows.part" > "$O/one.txt" 2>&1 \
    && mv "$O/rows.part" "$O/fcpa6-$a-$SET-$when.csv" && log "fcpa6 against $a, $when, done" || stop "fcpa6 against $a, $when" "$O/one.txt"
done; done
log "finished"
