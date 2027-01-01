#!/bin/bash
# The free look at five `formula` with 50 blinds (PLAN.md, "Before 16 machines") on N free machines with 4 cores, 15 GB of memory, 10 GB of disk. $0. From the repository's root, with the machine's own number and branch:
#   C=<the commit>; git fetch -q origin $C && git checkout -q --detach $C && COMMIT=$C MACHINE=3/5 BRANCH=claude/my-own bash docs/research/runs/stack_sizes/exam_50/look.sh
#   bash docs/research/runs/stack_sizes/exam_50/look.sh look            what it is doing
#   bash docs/research/runs/stack_sizes/exam_50/look.sh stop            ends it; what is whole is pushed. The start line goes on where it was
# It comes back at once. After any stop the same line goes on: what lies in ~/exam-50/look-B or was pushed isn't played again. It pushes its rows UNREAD every 15 minutes and a headline at the end.
# A machine that is through may take another share: the same line with another number.
# MACHINE=measure-1/2 instead of a share: noise and seconds of the exam's other kinds of tables, on its practice cards, never a mean (exam50.py measure). It wants all files of the exam and leaves out what isn't there.
# Files: ~/bots/five with its mend (big.patch), as in the exams before, and ~/bots/free50/strategy.bps. Every sha256 is checked (look.py). TRY=1: one session of 10 hands, never counted.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
R=docs/research/runs/stack_sizes/exam_50; export W=${W:-$HOME/exam-50}; O=$W/look-B${TRY:+-try}; mkdir -p "$O"
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$O/pid" ] && [ -r "/proc/$(cat "$O/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$O/pid")/cmdline" | grep -q "look.sh run"; }
if [ "${1:-}" = look ]; then
    tail -n 4 "$O/steps.txt"; tail -n 1 "$O/said.txt" 2>/dev/null
    if runs; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; fi; exit 0
fi
if [ "${1:-}" = stop ]; then
    runs || { echo "It doesn't run."; exit 0; }
    kill -TERM -- "-$(cat "$O/pid")" && say "stopped by hand"; read -r COMMIT MACHINE BRANCH < "$O/who"; sleep 1
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit"
[[ "${MACHINE:-}" =~ ^(measure-)?[0-9]+/[0-9]+$ ]] || fail "MACHINE=3/5, or measure-1/2"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch"
python3 $R/look.py share "${MACHINE#measure-}" > /dev/null || fail "the line above says why"
I=${MACHINE%/*} OF=${MACHINE#*/}; I=${I#measure-}
if [[ "$MACHINE" == measure-* ]]; then M=measure WHAT="MEASURING" PACK=$R/look-B-rows${TRY:+-try}/measured-$I-of-$OF.txt; else M="" WHAT=SHARE PACK=$R/look-B-rows${TRY:+-try}/share-$I-of-$OF.tar.xz; fi
export COMMIT MACHINE BRANCH

# The branch's older work stays in the history, and nothing of it in the tree. If the branch holds this commit already, its rows come along.
join() {
    git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
    ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
    if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD; else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD; fi
}
push() (    # HEADLINE [end]
    flock 8; mkdir -p "$(dirname "$PACK")"
    if [ -n "$M" ]; then cp "$O/measured.txt" "$PACK"; else (cd "$O" && find . -name 'formula.*.jsonl' | sort | tar -cJf pack.new --mtime=@0 --owner=0 --group=0 -T -) && mv "$O/pack.new" "$PACK"; fi
    git add -f "$PACK" && { git diff --cached --quiet && [ -z "${2:-}" ] || git commit -q --allow-empty -m "$1"; }
    for wait in 5 20 60 300 0; do git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" && exit 0; join; sleep $wait; done
    say "NOT PUSHED: the rows are only here"; exit 1
) 8> "$O/lock" 2>> "$O/push.txt"

NAME="50 BLINDS, THE LOOK, ${TRY:+A TRY, }$WHAT $I OF $OF"
if [ "${1:-}" = stop ]; then push "$NAME: stopped by hand, rows unread" end && echo "Stopped, and what is whole is pushed. The start line goes on where it was."; exit; fi
if [ "${1:-}" != run ]; then
    ! runs || { echo "It runs already."; exit 0; }
    [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
    git merge-base --is-ancestor "$COMMIT" HEAD || fail "this isn't the commit"
    git diff --quiet "$COMMIT" HEAD -- engine $R/look.py $R/look.sh $R/exam50.py $R/settings.json docs/research/runs/exam || fail "the engine or the programs aren't those of the commit"
    join || fail "branch $BRANCH can't be joined"
    [ -n "$M" ] || [ ! -e "$PACK" ] || tar -xJf "$PACK" -C "$O" --skip-old-files || fail "the pushed rows can't be unpacked"
    for old in "$HOME/told-exam" "$HOME/braver-exam" "$HOME/thinker-exam"; do [ ! -d "$old/cards" ] || [ -e "$W/cards" ] || ln -s "$old/cards" "$W/cards"; done
    echo "$COMMIT $MACHINE $BRANCH" > "$O/who"
    setsid nohup bash $R/look.sh run >> "$O/said.txt" 2>&1 < /dev/null 8>&- &
    echo $! > "$O/pid"; say "share $MACHINE started"; echo "Started. Look: bash $R/look.sh look"; exit 0
fi

# --- the detached part ---
if [ -z "${BIN:-}" ] || [ -z "${TRY:-}" ]; then
    (cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks) || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
    export BIN=$PWD/engine/target/release
fi
[ -n "$M" ] && : > "$O/measured.txt" || python3 $R/look.py files || { say "A FILE IS MISSING OR ANOTHER ONE: see $O/said.txt"; push "$NAME: A FILE IS MISSING OR ANOTHER ONE" end; exit 1; }
say "it plays"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread"; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
if [ -n "$M" ]; then
    LOOK=1 python3 $R/exam50.py measure "${SESSIONS:-4}" $(python3 $R/look.py tables "$I/$OF") > "$O/measured.txt" || { push "$NAME: STOPPED" end; say "STOPPED: $(tail -n 1 "$O/said.txt" | cut -c 1-200)"; exit 1; }
    push "$NAME: DONE" end && say "DONE AND PUSHED"
elif python3 $R/look.py play "$MACHINE" || { sleep 5; python3 $R/look.py play "$MACHINE"; }; then push "$NAME: ALL ITS ROWS ARE THERE" end && say "DONE AND PUSHED"
else push "$NAME: STOPPED" end; say "STOPPED: $(tail -n 1 "$O/said.txt" | cut -c 1-200)"; exit 1; fi
