#!/bin/bash
# The safer council on both files of a machine's pair (COUNCIL.md here). $0, 4 cores, about 45 minutes, after run.sh has said "finished".
#   M=1 bash docs/research/runs/trainer_hands/pairs/council.sh      on the machine that has the pair; M is 1 to 6
# Nothing else should run beside it, but nothing here goes by the clock: a slow machine only takes longer. The same command goes on after a stop.
# The lines go to the branch claude/pair-lines-$M, as run.sh's do. NOPUSH=1, SESSIONS= and MANY= are for a trial, M=7.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); M=${M:?}; T=${T:-4}; W=${W:-$HOME/pair-lab}; L="$W/lab"; O="$W/council"
[[ $M =~ ^[1-7]$ ]] || { echo "M is 1 to 6 (7 is the trial)"; exit 1; }
[ "$M" != 7 ] || [ -n "${NOPUSH:-}" ] || { echo "M=7 is a trial: NOPUSH=1"; exit 1; }
SESSIONS=${SESSIONS:-200} MANY=${MANY:-20000} PART=50
[ "$M" = 7 ] || [ "$SESSIONS $MANY" = "200 20000" ] || { echo "the sizes are the same on every machine"; exit 1; }
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; LAB="$CARGO_TARGET_DIR/release/examples/lab"; mkdir -p "$O"
E=$((1316685 + M)); [ "$M" != 7 ] || E=1316699      # this machine's players and cards at the weak kinds, as in run.sh
R="read=never-all-in+near-all-in&map=1"
COUNCIL=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["options"])' "$ROOT/docs/research/runs/exam/outside/council-pays-first.json") || exit 1
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/council-steps.txt"; }
save() { # what for
  python3 -I "$D/council.py" pack "$W" "$M" "$SESSIONS" "$MANY" > "$W/council.json" 2>> "$W/push.log" || log "pack FAILED: $(tail -1 "$W/push.log")"
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines" && cp "$W/council-steps.txt" "$D/lines/council-steps-$M.txt" && cp "$W/council.json" "$D/lines/council-$M.json"
  (cd "$ROOT" && git add "$D/lines" && { git diff --cached --quiet || git commit -qm "The council on the pairs, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } \
    && { git push -q origin "HEAD:claude/pair-lines-$M" || { git fetch -q origin "claude/pair-lines-$M" && git merge -q --no-edit FETCH_HEAD && git push -q origin "HEAD:claude/pair-lines-$M"; }; }) \
    2>> "$W/push.log" || log "push failed, the lines are kept"
}

python3 -I "$D/pairs.py" complete "$W/out" && [ -s "$L/lean-2.bps" ] && [ -s "$L/mwi-2.bps" ] || { echo "this machine's pair isn't complete: run.sh first"; exit 1; }
if [ -z "${NOBUILD:-}" ]; then
  log "build"; (cd "$ROOT/engine" && cargo build --release -p council --example lab) > "$W/council-build.txt" 2>&1 || { log "build FAILED: $(tail -c 300 "$W/council-build.txt")"; save "build failed"; exit 1; }
fi
(cd "$ROOT/engine/crates" && cat council/src/*.rs council/examples/lab.rs council/data/*.bin exam/src/{tables,people,amateur,spot}.rs exam/data/*.bin arena/src/*.rs blueprint/src/*.rs lbr/src/*.rs nlhe/src/*.rs outside/src/*.rs outside/src/plcp/*.rs) \
  | sha256sum | cut -d" " -f1 > "$O/program.sha256"
echo "$COUNCIL" > "$O/options.txt"

play() { # rows, what lab gets
  local f="$O/$1.csv"; shift; [ -s "$f" ] && return
  "$LAB" "$@" --tables $E --seed $E --threads $T --out "$W/council.part" > "$W/council.out" 2> "$W/council.err" && [ -s "$W/council.part" ] && mv "$W/council.part" "$f" \
    && log "$(basename "$f" .csv) done" || log "$(basename "$f" .csv) FAILED: $(tail -c 300 "$W/council.err")"
}
file() { echo "$L/$1-2.bps?tables=$L/k60&$R"; }
# Both plain files on many sessions, the second step of the reading. The first 4,000 are the pair's own test at these tables, which proves that these are the same cards.
for t in formula amateur learned; do for x in lean mwi; do play "plain-$x-$t" --file "$(file $x)" --table $t --sessions $MANY --price 0; done; done; save "the plain files"
# The council on each of them beside the plain one, the first sessions of the same.
for ((i = 0; i < SESSIONS; i += PART)); do
  for t in formula amateur learned; do for x in lean mwi; do play "council-$x-$t-$i" --file "$(file $x)" --arms "$COUNCIL" --table $t --first $i --sessions $PART --price 240; done; done; save "$((i + PART)) sessions a kind"
done
python3 -I "$D/council.py" complete "$W/council.json" && log "council $M finished" || log "council $M: something is missing, run it again"
save "the end"
