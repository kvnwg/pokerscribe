#!/bin/bash
# "May search use leaf tables made from an older file?" (PLAN.md here). One machine, 4 cores, $0. The same command goes on after a stop.
#   L=folder with lab.sh's k10 and k10s  BIN=engine/target/release  T=4  ROUNDS=n  bash run.sh
# It trains one lab file of today's tree with today's trainer, saved at a quarter and at the end, a stranger the same way on other card
# groups, makes both files' leaf tables, and plays.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; T=${T:-4}; ROUNDS=${ROUNDS:?}; SESSIONS=${SESSIONS:-4}
OLD=51200000; NEW=204800000; SEED=1316662; W=${W:-$L/old_tables}; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
train() { # name, card tables, seed, until, more options: today's tree with today's trainer
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[437500,17500000]}}" > "$W/$1.json"
  "$BIN/blueprint" train --spec "$W/$1.json" --dir "$W/run-$1" --until "$4" ${5:-} --threads "$T" --every-minutes 15 --report-minutes 5 >> "$W/$1.jsonl" 2> "$W/$1.err" || { log "train $1 FAILED"; exit 1; }
}
if [ ! -s "$W/new.bps" ]; then
  log "train to $NEW, saved at $OLD"
  train new k10 1317333 $NEW "--snapshots $OLD"
  mv "$W/run-new/strategy-$OLD.bps" "$W/old.bps" && mv "$W/run-new/strategy-$NEW.bps" "$W/new.bps" && rm -r "$W/run-new"
fi
if [ ! -s "$W/stranger.bps" ]; then
  log "train the stranger to $OLD"
  train stranger k10s 1317339 $OLD
  mv "$W/run-stranger/strategy-$OLD.bps" "$W/stranger.bps" && rm -r "$W/run-stranger"
fi
seed=1317334; for f in new old; do
  [ -s "$W/$f.bps.leaf" ] || { log "leaf tables $f"; "$BIN/search" leaf --strategy "$W/$f.bps" --tables "$L/k10" --deals 20000 --lanes 16 --threads "$T" --seed $seed > "$W/leaf-$f.json" 2> "$W/leaf-$f.err" || { log "leaf tables $f FAILED"; exit 1; }; }
  seed=$((seed + 1))
done
FILE="blueprint:$W/new.bps?tables=$L/k10&read=never-all-in+near-all-in&map=1"
OWN="search6:$W/new.bps?tables=$L/k10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&map=1&cache=64&flops=two&blind=0.2&multi=off"
ARMS="$FILE,$OWN,$OWN&leaf-of=$W/old.bps"; STRANGER="blueprint:$W/stranger.bps?tables=$L/k10s&read=never-all-in+near-all-in&map=1"
for ((r = 0; r < ROUNDS; r++)); do
  first=$((r * SESSIONS)); k=0
  for t in stations formula amateur learned strangers; do
    k=$((k + 1)); case $t in stations) table=strong:sim:station;; strangers) table="strong:$STRANGER";; *) table=$t;; esac
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed $SEED --stream $k --table "$table" --arms "$ARMS" --sessions "$SESSIONS" --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, f = sys.argv[1:3]; x = json.load(open(sys.argv[3])); print(json.dumps({"table": t, "base": "new", "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' "$t" "$first" "$W/one.json" >> "$W/lines.jsonl" && log "$t from $first done"
  done
done
log finished; python3 "$D/read.py" "$W/lines.jsonl"
