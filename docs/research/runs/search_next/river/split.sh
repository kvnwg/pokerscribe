#!/bin/bash
# One free machine's share of the river match (PLAN.md, SPLIT.md here): search on the river alone against the plain file. $0, 4 cores.
#   M=1 bash docs/research/runs/search_next/river/split.sh        from a checkout of claude/search-river-1; M is 1 to 6
# It builds, makes a base and a stranger of its own, then plays ROUNDS rounds and stops. After every round the lines go to the branch
# claude/river-lines-$M. The same command goes on after a stop. NOPUSH=1, U= and N= are for a trial with tiny sizes.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); M=${M:?}; T=${T:-4}; W=${W:-$HOME/river-lab}; L="$W/lab"
SEED=1316678; U=${U:-51200000}; ROUNDS=${ROUNDS:-4}; N=${N:-50}; BIN=${BIN:-$ROOT/engine/target/release}; mkdir -p "$L"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
[[ $M =~ ^[1-6]$ ]] || { echo "M is 1 to 6"; exit 1; }
[ -n "${NOBUILD:-}" ] || (cd "$ROOT/engine" && cargo build --release -p blueprint -p abstraction -p exam) || { log "BUILD FAILED"; exit 1; }
cards() { # folder, seed
  [ -s "$L/$1/done" ] && return
  log "card tables $1"
  "$BIN/abstraction-build" build --buckets 10 --seed "$2" --river-feature equity --turn-histogram equity --out "$L/$1" > "$L/$1.txt" 2>&1 || { log "card tables FAILED"; exit 1; }
  date -u > "$L/$1/done"
}
train() { # file, card tables, seed: today's tree with today's trainer
  [ -s "$L/$1.bps" ] && return
  log "train $1"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$L/$2\",\"training\":{\"seed\":$3,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[437500,17500000]}}" > "$L/$1.json"
  "$BIN/blueprint" train --spec "$L/$1.json" --dir "$L/run-$1" --until "$U" --threads "$T" --every-minutes 15 --report-minutes 5 >> "$L/$1.jsonl" 2> "$L/$1.err" || { log "train $1 FAILED"; exit 1; }
  mv "$L/run-$1/strategy-$U.bps" "$L/$1.bps" && rm -r "$L/run-$1"
}
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines" && cp "$W/steps.txt" "$D/lines/steps-$M.txt" && { [ ! -s "$W/lines.jsonl" ] || cp "$W/lines.jsonl" "$D/lines/lines-$M.jsonl"; }
  (cd "$ROOT" && git add "$D/lines" && git commit -qm "The river match, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/river-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
cards k10 1317283; cards k10s 1317284; save "card tables"
train "B$M" k10 $((1317312 + M)); save "base trained"; train "S$M" k10s $((1317318 + M)); save "stranger trained"
C="read=never-all-in+near-all-in&map=1"
FILE="blueprint:$L/B$M.bps?tables=$L/k10&$C"; STRANGER="blueprint:$L/S$M.bps?tables=$L/k10s&$C"
S="search6:$L/B$M.bps?tables=$L/k10&$C&streets=river&iters=400/300/1000&min=32&blind=0.2"
ARMS="$FILE,$S&multi=off,$S&multi=average&miters=6976/33984/32768&mmin=4096&mcache=32&mkeys=bucket"
log "ready"
for ((r = 0; r < ROUNDS; r++)); do
  for t in strangers stations formula amateur learned; do
    case $t in strangers) k=1; table="strong:$STRANGER"; n=$((6 * N));; stations) k=2; table=strong:sim:station; n=$N;; formula) k=3; table=$t; n=$N;; amateur) k=4; table=$t; n=$N;; learned) k=5; table=$t; n=$N;; esac
    first=$((M * 100000 + r * n))
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed $SEED --stream $k --table "$table" --arms "$ARMS" --sessions "$n" --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, b, f = sys.argv[1:4]; x = json.load(open(sys.argv[4])); print(json.dumps({"table": t, "base": b, "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' \
      "$t" "B$M" "$first" "$W/one.json" >> "$W/lines.jsonl" && log "$t from $first done"
  done
  save "round $((r + 1)) of $ROUNDS"
done
played=$(wc -l < "$W/lines.jsonl"); [ "$played" = $((5 * ROUNDS)) ] && log "machine $M finished" || log "machine $M: $played of $((5 * ROUNDS)) lines, run it again"
save "the end"
