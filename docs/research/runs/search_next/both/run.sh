#!/bin/bash
# "Both together" (PLAN.md here): the file, the council, search on the river, and both, on the same cards. $0, 4 cores, about 2.6 hours.
#   M=1 bash docs/research/runs/search_next/both/run.sh       from a checkout of claude/council-river-1, on the machine that played the river match as M
# It uses that machine's base and stranger (B$M.bps, S$M.bps and the card tables k10, k10s in $L), plays ROUNDS rounds and stops. After every round
# the lines go to the branch claude/both-lines-$M. The same command goes on after a stop. NOPUSH=1, ROUNDS=, N=, B= and S= are for trials.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); M=${M:?}; T=${T:-4}; L=${L:-$HOME/river-lab/lab}; W=${W:-$HOME/both-lab}
SEED=${SEED:-1316683}; ROUNDS=${ROUNDS:-14}; N=${N:-20}; BIN=${BIN:-$ROOT/engine/target/release}; B=${B:-B$M}; S=${S:-S$M}; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
for f in "$L/$B.bps" "$L/$S.bps" "$L/k10" "$L/k10s"; do [ -e "$f" ] || { log "$f is missing"; exit 1; }; done
[ -n "${NOBUILD:-}" ] || (cd "$ROOT/engine" && cargo build --release -p exam) || { log "BUILD FAILED"; exit 1; }
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines" && cp "$W/steps.txt" "$D/lines/steps-$M.txt" && { [ ! -s "$W/lines.jsonl" ] || cp "$W/lines.jsonl" "$D/lines/lines-$M.jsonl"; }
  (cd "$ROOT" && git add "$D/lines" && git commit -qm "Both together, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/both-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
R="read=never-all-in+near-all-in&map=1"; FILE="$L/$B.bps?tables=$L/k10&$R"
C="council:$FILE&kinds=GTDR&notes=on&gate=on&pays=0.06&credit=7.5&hedge=0.3&salt=1&asked=12&set=0&home=seat"
ARMS="blueprint:$FILE,$C,over:streets=river&blind=0.2@blueprint:$FILE,$C&river=0.2"
log "ready"
for ((r = 0; r < ROUNDS; r++)); do
  for t in formula amateur learned strangers; do
    n=$N; case $t in strangers) k=1; n=$(((N + 1) / 2)); table="strong:blueprint:$L/$S.bps?tables=$L/k10s&$R";; formula) k=3; table=$t;; amateur) k=4; table=$t;; learned) k=5; table=$t;; esac
    first=$((M * 100000 + r * n))
    grep -q "\"table\": \"$t\", .*\"first\": $first," "$W/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed "$SEED" --stream $k --table "$table" --arms "$ARMS" --sessions "$n" --first "$first" --hands 300 --threads "$T" > "$W/one.json" 2> "$W/one.err" || { log "$t from $first FAILED: $(tail -c 300 "$W/one.err")"; continue; }
    python3 -c 'import json, sys; t, b, f = sys.argv[1:4]; x = json.load(open(sys.argv[4])); print(json.dumps({"table": t, "base": b, "first": int(f), **{k: v for k, v in x.items() if k != "first"}}))' \
      "$t" "$B" "$first" "$W/one.json" >> "$W/lines.jsonl" && log "$t from $first done"
  done
  save "round $((r + 1)) of $ROUNDS"
done
played=$(wc -l < "$W/lines.jsonl"); [ "$played" = $((4 * ROUNDS)) ] && log "machine $M finished" || log "machine $M: $played of $((4 * ROUNDS)) lines, run it again"
save "the end"
