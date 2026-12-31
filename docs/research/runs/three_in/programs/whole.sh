#!/bin/bash
# The test of the whole bot (../INSIDE.md) on N free machines with 4 cores, 15 GB of memory, 15 GB of disk. $0. From the repository's root, with the machine's own number and branch:
#   C=<the commit>; git fetch -q origin $C && git checkout -q --detach $C && COMMIT=$C MACHINE=1/10 BRANCH=claude/my-own bash docs/research/runs/three_in/programs/whole.sh
#   bash docs/research/runs/three_in/programs/whole.sh look            what it is doing
# TABLES=second,amateur in front of it: this machine plays all pieces of these tables and needs only their files. The same TABLES again after a stop.
# It comes back at once. After any stop the same line goes on: what lies in ~/three-whole or was pushed isn't played again. It pushes its rows UNREAD every 20 minutes and a headline at the end.
# Files: ~/bots/five with its mend (big.patch), ~/bots/second (small form), ~/bots/stranger, ~/bots/big-tree, as in the exams; every sha256 is checked (whole.py). LAB=folder and PRACTICE=1: a try on lab files, one session a table, never counted.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
# Another test with the same way of playing (../../two_gears/programs/real.sh) names its own folder, program and headline.
export R=${R:-docs/research/runs/three_in} PROGRAM=${PROGRAM:-whole.py} TITLE=${TITLE:-THREE IN, THE WHOLE BOT}; S=docs/research/runs/three_in/programs; export W=${W:-$HOME/three-whole}; mkdir -p "$W/bin" "$W/rows"
say() { echo "$(date -u +%FT%TZ) $*" >> "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" | grep -q "whole.sh run"; }
if [ "${1:-}" = look ]; then
    tail -n 4 "$W/steps.txt"; if runs; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 4 "$W/said.txt"; fi; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit"
[[ "${MACHINE:-}" =~ ^[0-9]+/[0-9]+$ ]] || fail "MACHINE=1/10"
I=${MACHINE%/*} OF=${MACHINE#*/}; [ "$I" -ge 1 ] && [ "$I" -le "$OF" ] || fail "MACHINE=1/10"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch"
PACK=$R/whole${PRACTICE:+-practice}/machine-$I-of-$OF.tar.xz
export COMMIT MACHINE BRANCH TABLES=${TABLES:-}
python3 "$R/programs/$PROGRAM" share "$MACHINE" > /dev/null || fail "the line above says why"

# The branch's older work stays in the history, and nothing of it in the tree. If the branch holds this commit already, its rows come along.
join() {
    git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
    ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
    if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD; else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD; fi
}
push() (    # HEADLINE
    flock 9; mkdir -p "$(dirname "$PACK")"
    (cd "$W/rows" && find . -name '*.jsonl' | sort | tar -cJf "$W/pack.new" --mtime=@0 --owner=0 --group=0 -T -) && mv "$W/pack.new" "$PACK"
    git add -f "$PACK" && { git diff --cached --quiet && [ -z "${2:-}" ] || git commit -q --allow-empty -m "$1"; }
    for wait in 5 20 60 300 0; do git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" && exit 0; join; sleep $wait; done
    say "NOT PUSHED: the rows are only here"; exit 1
) 9> "$W/lock" 2>> "$W/push.txt"

if [ "${1:-}" != run ]; then
    ! runs || { echo "It runs already."; exit 0; }
    [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
    git merge-base --is-ancestor "$COMMIT" HEAD || fail "this isn't the commit"
    git diff --quiet "$COMMIT" HEAD -- engine $S $R/programs || fail "the engine or the programs aren't those of the commit"
    join || fail "branch $BRANCH can't be joined"
    [ ! -e "$PACK" ] || tar -xJf "$PACK" -C "$W/rows" --skip-old-files || fail "the pushed rows can't be unpacked"
    for old in "$HOME/braver-exam" "$HOME/thinker-exam"; do [ ! -d "$old/cards" ] || [ -e "$W/cards" ] || ln -s "$old/cards" "$W/cards"; done
    setsid nohup bash $S/whole.sh run >> "$W/said.txt" 2>&1 < /dev/null 9>&- &
    echo $! > "$W/pid"; say "machine $MACHINE started"; echo "Started. Look: bash ${SELF:-$S/whole.sh} look"; exit 0
fi

# --- the detached part ---
NAME="$TITLE, ${PRACTICE:+PRACTICE, }MACHINE $I OF $OF"
[ -n "${PRACTICE:-}" ] && [ -x "$W/bin/forks" ] || { (cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks) && mkdir -p "$W/bin" && cp engine/target/release/abstraction-build engine/target/release/examples/forks "$W/bin/"; } || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
export BIN=$W/bin T=4
[ -n "${LAB:-}" ] || python3 $R/programs/$PROGRAM files || { say "A FILE IS MISSING OR ANOTHER ONE: see said.txt"; exit 1; }
(while sleep "${EVERY:-1200}"; do push "$NAME: rows, unread"; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
bad=
while read -r table first count; do
    f=$W/rows/$table-$first-$count.jsonl
    [ -s "$f" ] || { python3 $R/programs/$PROGRAM play "$table" "$first" "$count" > "$f.new" 2>> "$W/said.txt" < /dev/null && mv "$f.new" "$f"; } || bad="$bad $table:$first"
    say "$table, from session $first"
done < <(python3 $R/programs/$PROGRAM share "$MACHINE")
if [ -z "$bad" ]; then push "$NAME: ALL ITS ROWS ARE THERE" end && say "DONE AND PUSHED"; else push "$NAME: STOPPED AT$bad" end; say "STOPPED AT$bad"; exit 1; fi
