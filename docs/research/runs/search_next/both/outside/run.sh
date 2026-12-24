#!/bin/bash
# "Both together" on the outside bot's file (PLAN.md here): that file, the council on it, search on the river on it, and both, on the same cards.
# $0, 4 cores, on a machine that has the file and played its river match (docs/research/runs/outside_bot/river). From a checkout of claude/council-river-1:
#   M=1 B="FILE.plcp?tables=DIR" TABLES="ours copies ..." [LAB="blueprint:FILE?tables=DIR&..."] bash docs/research/runs/search_next/both/outside/run.sh
# TABLES: ours (five of the lab file, needs LAB: the very one of the river match), copies (five of the plain file), formula, amateur, learned. It plays STRONG
# sessions at each of the first two and WEAK at each of the others, N at a time, every table in turn, and stops. After every round the lines go to the branch
# claude/both-outside-$M. The same command goes on after a stop. If two machines share a table, each plays its part: STRONG= and WEAK= say how much, and M
# keeps their cards apart. NOPUSH=1, SEED= and BIN= are for trials.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); M=${M:?}; B=${B:?}; TABLES=${TABLES:?}; T=${T:-4}; W=${W:-$HOME/both-outside}
SEED=${SEED:-1316668}; STRONG=${STRONG:-200}; WEAK=${WEAK:-600}; N=${N:-40}; BIN=${BIN:-$ROOT/engine/target/release}; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
[ -n "${NOBUILD:-}" ] || (cd "$ROOT/engine" && cargo build --release -p exam) || { log "BUILD FAILED"; exit 1; }
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines" && cp "$W/steps.txt" "$D/lines/steps-$M.txt" && { [ ! -s "$W/lines.jsonl" ] || cp "$W/lines.jsonl" "$D/lines/lines-$M.jsonl"; }
  (cd "$ROOT" && git add "$D/lines" && git commit -qm "Both together on the outside file, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/both-outside-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
C="council:plcp:$B&map=1&kinds=GTDR&notes=on&gate=on&pays=0.06&credit=7.5&hedge=0.3&salt=1&asked=12&set=0&home=seat"
ARMS="plcp:$B,$C,over:streets=river&blind=0.2@plcp:$B,$C&river=0.2"
log "ready: $TABLES"
played=0; want=0
for ((r = 0; r * N < (STRONG > WEAK ? STRONG : WEAK); r++)); do
  for t in $TABLES; do
    most=$WEAK
    case $t in ours) k=1; most=$STRONG; table="strong:${LAB:?}";; copies) k=2; most=$STRONG; table="strong:plcp:$B";; formula) k=3; table=$t;; amateur) k=4; table=$t;; learned) k=5; table=$t;; *) log "no table $t"; exit 2;; esac
    n=$((most - r * N)); [ $n -le 0 ] && continue; [ $n -gt "$N" ] && n=$N
    first=$((M * 100000 + r * N)); want=$((want + 1))
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && { played=$((played + 1)); continue; }
    "$BIN/exam" play --seed "$SEED" --stream $k --table "$table" --arms "$ARMS" --sessions "$n" --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, f = sys.argv[1:3]; x = json.load(open(sys.argv[3])); print(json.dumps({"table": t, "base": "B", "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' \
      "$t" "$first" "$W/one.json" >> "$W/lines.jsonl" && played=$((played + 1)) && log "$t from $first done"
  done
  save "round $((r + 1))"
done
[ "$played" = "$want" ] && log "machine $M finished" || log "machine $M: $played of $want lines, run it again"
save "the end"
