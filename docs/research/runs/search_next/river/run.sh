#!/bin/bash
# "Is search on the river alone better than the plain file?" (PLAN.md here). One free machine, 4 cores, $0. The same command goes on after a stop.
#   L=folder with lab.sh's k10 and k10s  BIN=engine/target/release  T=4  [ROUNDS=n]  bash run.sh
# It trains two bases of today's tree with today's trainer and a stranger to each, then plays ROUNDS rounds, one base a round. ROUNDS=0 makes the files only.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; T=${T:-4}; W=${W:-$L/river}; SEED=${SEED:-1316664}; ROUNDS=${ROUNDS:-20}; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
train() { # name, card tables, seed, until, more options
  [ -s "$W/$1.bps" ] && return
  log "train $1"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[437500,17500000]}}" > "$W/$1.json"
  "$BIN/blueprint" train --spec "$W/$1.json" --dir "$W/run-$1" --until "$4" ${5:-} --threads "$T" --every-minutes 15 --report-minutes 5 >> "$W/$1.jsonl" 2> "$W/$1.err" || { log "train $1 FAILED"; exit 1; }
  [ -z "${5:-}" ] || mv "$W/run-$1/strategy-51200000.bps" "$W/$1-quarter.bps"
  mv "$W/run-$1/strategy-$4.bps" "$W/$1.bps" && rm -r "$W/run-$1"
}
train S2 k10s 1317340 51200000; train B2 k10 1317338 51200000; train S1 k10s 1317339 51200000
train B1 k10 1317333 204800000 "--snapshots 51200000"
C="read=never-all-in+near-all-in"
for ((r = 0; r < ROUNDS; r++)); do
  b=$((r % 2 + 1)); FILE="blueprint:$W/B$b.bps?tables=$L/k10&$C&map=1"; STRANGER="blueprint:$W/S$b.bps?tables=$L/k10s&$C&map=1"
  S="search6:$W/B$b.bps?tables=$L/k10&$C&map=1&streets=river&iters=400/300/1000&min=32&blind=0.2"
  ARMS="$FILE,$S&multi=off,$S&multi=average&miters=6976/33984/32768&mmin=4096&mcache=32&mfocus=on&mkeys=bucket"
  for t in strangers stations formula amateur learned; do
    case $t in strangers) k=1; table="strong:$STRANGER"; n=300;; stations) k=2; table=strong:sim:station; n=50;; formula) k=3; table=$t; n=50;; amateur) k=4; table=$t; n=50;; learned) k=5; table=$t; n=50;; esac
    first=$((r * n))
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed $SEED --stream $k --table "$table" --arms "$ARMS" --sessions $n --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, b, f = sys.argv[1:4]; x = json.load(open(sys.argv[4])); print(json.dumps({"table": t, "base": b, "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' \
      "$t" "B$b" "$first" "$W/one.json" >> "$W/lines.jsonl" && log "$t from $first done"
  done
done
log finished; [ "$ROUNDS" = 0 ] || python3 "$D/read.py" "$W/lines.jsonl"
