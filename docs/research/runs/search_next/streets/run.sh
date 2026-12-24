#!/bin/bash
# One free machine's share of the match in PLAN.md: which street brings search's gain? $0, 4 cores, 16 GB, about 10 GB of disk.
#   M=0 [ROUNDS=n] [RES=folder in the repo BRANCH=branch] W=work folder bash docs/research/runs/search_next/streets/run.sh
# M is the machine's number, 0 to 9. Even machines play base file 1 against stranger 1, odd ones base file 2 against stranger 2.
# It builds, makes its own files, then plays ROUNDS rounds and stops. One line a table and round goes to $W/lines.jsonl, and with RES set
# to the branch after every round. The same command goes on after a stop.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); W=${W:?}; M=${M:?}; T=${T:-4}; L="$W/lab"
ROUNDS=${ROUNDS:-200}; HOURS=${HOURS:-8}; SESSIONS=${SESSIONS:-4}; SEED=1316663; BIN=${BIN:-$ROOT/engine/target/release}; mkdir -p "$L"
U=${U:-51200000} # with 10 card groups, as often a visit to each spot as R+'s 1,024 million with 200
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
[[ $M =~ ^[0-9]$ ]] || { echo "M is 0 to 9"; exit 1; }
[ -n "${NOBUILD:-}" ] || (cd "$ROOT/engine" && cargo build --release -p blueprint -p search -p abstraction -p exam) || { log "BUILD FAILED"; exit 1; }
b=$((M % 2 + 1))
cards() { [ -s "$L/$1/flop.abs" ] || { log "card tables $1"; "$BIN/abstraction-build" build --buckets 10 --seed "$2" --river-feature equity --turn-histogram equity --out "$L/$1" > "$L/$1.txt" 2>&1 || { log "card tables FAILED"; exit 1; }; }; }
train() { # file, card tables, seed: today's tree with today's trainer
  [ -s "$L/$1.bps" ] && return
  log "train $1"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[437500,17500000]}}" > "$L/$1.json"
  "$BIN/blueprint" train --spec "$L/$1.json" --dir "$L/run-$1" --until $U --threads "$T" --every-minutes 15 --report-minutes 5 > "$L/$1.jsonl" 2> "$L/$1.err" || { log "train $1 FAILED"; exit 1; }
  mv "$L/run-$1/strategy-$U.bps" "$L/$1.bps" && rm -r "$L/run-$1"
}
cards k10 1317283; cards k10s 1317284; train "B$b" k10 $((1317336 + b)); train "S$b" k10s $((1317338 + b))
[ -s "$L/B$b.bps.leaf" ] || { log "leaf tables"; "$BIN/search" leaf --strategy "$L/B$b.bps" --tables "$L/k10" --deals 20000 --lanes 16 --threads "$T" --seed $((1317286 + b)) > "$L/leaf$b.json" 2> "$L/leaf$b.err" || { log "leaf tables FAILED"; exit 1; }; }
FILE="blueprint:$L/B$b.bps?tables=$L/k10&read=never-all-in+near-all-in&map=1"; STRANGER="blueprint:$L/S$b.bps?tables=$L/k10s&read=never-all-in+near-all-in&map=1"
S="search6:$L/B$b.bps?tables=$L/k10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&map=1&cache=64&blind=0.2&multi=off"
ARMS="$FILE,$S&streets=river,$S&streets=flop,$S&streets=flop+river"
log "ready"; end=$(($(date +%s) + $(python3 -c "print(int(3600 * $HOURS))")))
for ((r = 0; r < ROUNDS && $(date +%s) < end; r++)); do
  for t in strangers stations formula amateur learned; do
    case $t in strangers) k=1; table="strong:$STRANGER"; n=$((8 * SESSIONS));; stations) k=2; table=strong:sim:station; n=$SESSIONS;; formula) k=3; table=$t; n=$SESSIONS;; amateur) k=4; table=$t; n=$SESSIONS;; learned) k=5; table=$t; n=$SESSIONS;; esac
    first=$((M * 100000 + r * n))
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed $SEED --stream $k --table "$table" --arms "$ARMS" --sessions $n --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, b, f = sys.argv[1:4]; x = json.load(open(sys.argv[4])); print(json.dumps({"table": t, "base": b, "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' \
      "$t" "B$b" "$first" "$W/one.json" >> "$W/lines.jsonl" && log "$t from $first done"
  done
  if [ -n "${RES:-}" ]; then
    mkdir -p "$RES" && cp "$W/lines.jsonl" "$RES/lines-$M.jsonl" && cp "$W/steps.txt" "$RES/steps-$M.txt" && (cd "$ROOT" && git add "$RES" && git commit -qm "Which street, machine $M, round $r" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:${BRANCH:?}") 2>> "$W/push.log" || log "push failed, the lines are kept"
  fi
done
log "machine $M finished"; python3 "$D/read.py" "$W/lines.jsonl"
