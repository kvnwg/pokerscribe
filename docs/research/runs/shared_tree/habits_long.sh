#!/bin/bash
# DECIDE.md, point 5: somebody with one habit (he re-raises to 5 times the bet; that, and he opens to 6 blinds) sits among five of `five`, among five of today's tree, and, shown only,
# among five of `wide`. The files are the long tests' of 160 minutes, the program is main's (../exam/thinker/holes/habits.sh). $0, 4 cores, about 15 minutes (estimated).
#   M=4 setsid nohup bash docs/research/runs/shared_tree/habits_long.sh > ~/habits-long.txt 2>&1 < /dev/null &        on machine 2, 3 or 4, may be started at any time
# It waits until five_long.sh has trained `five` and played its games here, builds only then, and disturbs no training. The same command goes on after a stop.
# The rows go UNREAD to the branch claude/next-tree-lines-$M, folder shared_tree/lines/five-$M/habits. A trial: TINY=1 M=0 with FILES="five=... mwi=..." CARDS=...
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); M=${M:?}; AT=242b9a527
L=${LAB:-$HOME/next-tree-lab}/longer; CARDS=${CARDS:-$L/k36}; FILES=${FILES:-five=$L/five/files/five-160.bps mwi=$L/files/mwi-160.bps wide=$L/files/wide-160.bps}
SRC=${SRC:-$HOME/habits-main}; O=${OUT:-$L/five/habits}; mkdir -p "$O"; COUNT=${COUNT:-60}; S=$((1319092 + M - 2))
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$O/steps.txt"; }
[[ $M =~ ^[2-4]$ ]] || { [ "$M" = 0 ] && [ -n "${TINY:-}" ] && S=1319111 COUNT=4; } || { echo "M is 2, 3 or 4 (0 with TINY=1 is a trial)"; exit 1; }
if [ "$M" != 0 ]; then
  log "waits for five's games"; until [ -s "$L/five/out/wide-t-five.csv" ]; do sleep 10; done
fi
[ -d "$SRC" ] || { git -C "$ROOT" fetch -q origin main; git -C "$ROOT" worktree add -q --detach "$SRC" $AT || { log "FAILED: no checkout of $AT"; exit 1; }; }
BIN="$SRC/engine/target/release/examples"
[ -x "$BIN/forks" ] || { log "build"; (cd "$SRC/engine" && cargo build --release -p exam --example forks) > "$O/build.txt" 2>&1 || { log "FAILED: $(tail -c 300 "$O/build.txt")"; exit 1; }; }
for x in $FILES; do name=${x%%=*}; file=${x#*=}; [ -s "$O/$name.jsonl" ] && continue; [ -s "$file" ] || { log "missing: $file"; continue; }
  a="blueprint:$file?tables=$CARDS&read=never-all-in+near-all-in&map=1"
  "$BIN/forks" --plain "$a" --arms "free:trick:three=5:$a,free:trick:open=6+three=5:$a" --table "strong:$a" --seed $S --hands 500 --count "$COUNT" --pairs 300 --ways own,all --each no --threads 4 > "$O/$name.part" 2> "$O/$name.err" \
    && mv "$O/$name.part" "$O/$name.jsonl" && log "$name done" || { log "$name FAILED: $(tail -c 300 "$O/$name.err")"; exit 1; }
done
log "the habits are through"
[ "$M" = 0 ] && exit 0
to="$D/lines/five-$M/habits"; mkdir -p "$to"; cp "$O/steps.txt" "$to/"; tar cJf "$to/rows.tar.xz" -C "$O" $(cd "$O"; ls ./*.jsonl)
for try in 1 2 3 4 5; do
  (cd "$ROOT" && git add "$to" && { git diff --cached --quiet || git commit -qm "HABITS, machine $M: played, unread" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$O/push.log" && break; sleep $((try * 7))
done
