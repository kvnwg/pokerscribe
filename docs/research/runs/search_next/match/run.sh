#!/bin/bash
# One free machine's share of the lab match in MATCH.md. $0, 4 cores, 16 GB, about 10 GB of disk.
#   M=0 [ROUNDS=n] [RES=folder in the repo BRANCH=branch] W=work folder bash docs/research/runs/search_next/match/run.sh
# M is the machine's number, 0 to 9. Even machines play base file 1 against stranger 1, odd ones base file 2 against stranger 2.
# It builds, makes its own files (about two hours), then plays ROUNDS rounds of the five tables and stops. One line a table and round
# goes to $W/lines.jsonl, and with RES set to the branch after every round. The same command goes on after a stop.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); W=${W:?}; M=${M:?}; T=${T:-4}
ROUNDS=${ROUNDS:-16}; SESSIONS=${SESSIONS:-4}; SEED=1316661; export L="$W/lab" BIN="${BIN:-$ROOT/engine/target/release}" T; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
[[ $M =~ ^[0-9]$ ]] || { echo "M is 0 to 9"; exit 1; }
[ -n "${NOBUILD:-}" ] || (cd "$ROOT/engine" && cargo build --release -p blueprint -p search -p abstraction -p exam) || { log "BUILD FAILED"; exit 1; }
b=$((M % 2 + 1)); FILES="$b S$b" bash "$D/../lab.sh" || exit 1
F="$L/M$b.bps"; TWO="search6:$F?tables=$L/k10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&map=1&cache=64&flops=big&blind=0.2&multi=off"
# The repaired setting that step 6.2 chose (README.md): 32,768 iterations on the river, 20% blind guess. Written here before the match and
# not changed in it. Both searchers have the blind share, so big pots are all that parts them. flops=big: only hands whose flop three or more
# see are searched. In the others the two would play the same moves, so their difference doesn't change and the time is saved.
ALL="${TWO%&multi=off}&multi=average&miters=6976/33984/32768&mmin=4096&mcache=32&mfocus=on&mkeys=bucket"
FILE="blueprint:$F?tables=$L/k10&read=never-all-in+near-all-in&map=1"; STRANGER="blueprint:$L/MS$b.bps?tables=$L/k10s&read=never-all-in+near-all-in&map=1"
python3 "$ROOT/tools/multiway_guard.py" "$TWO" "$ALL" || exit 2
for ((r = 0; r < ROUNDS; r++)); do
  k=0
  for t in stations formula amateur learned strangers; do
    k=$((k + 1)); case $t in stations) table=strong:sim:station;; strangers) table="strong:$STRANGER";; *) table=$t;; esac
    n=$SESSIONS; [ $t = stations ] && n=$((2 * SESSIONS)) # the widest spread, so twice the sessions
    first=$((M * 100000 + r * n))
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed $SEED --stream $k --table "$table" --arms "$FILE,$TWO,$ALL" --sessions $n --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, b, f = sys.argv[1:4]; x = json.load(open(sys.argv[4])); print(json.dumps({"table": t, "base": b, "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' \
      "$t" "M$b" "$first" "$W/one.json" >> "$W/lines.jsonl" && log "$t from $first done"
  done
  if [ -n "${RES:-}" ]; then
    mkdir -p "$RES" && cp "$W/lines.jsonl" "$RES/lines-$M.jsonl" && cp "$W/steps.txt" "$RES/steps-$M.txt" && (cd "$ROOT" && git add "$RES" && git commit -qm "Lab match, machine $M, round $r" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:${BRANCH:?}") 2>> "$W/push.log" || log "push failed, the lines are kept"
  fi
done
log "machine $M finished"; python3 "$D/read.py" "$W/lines.jsonl"
