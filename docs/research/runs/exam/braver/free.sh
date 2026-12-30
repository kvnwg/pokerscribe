#!/bin/bash
# The exam of the braver council on one of N free machines: 4 cores, 15 GB of memory, 15 GB of free disk. $0. `braver.py start N` prints the text that says all this to the machine.
#   COMMIT=... MACHINE=3/18 BRANCH=claude/my-own bash docs/research/runs/exam/braver/free.sh        starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/exam/braver/free.sh look                                                 what it is doing, and what waits
# It builds the engine, checks every file against its sha256, plays its share, and pushes the rows UNREAD to BRANCH every 20 minutes. Then the headline, and then a second share: its neighbour's,
# from the end backwards. `join` alone puts the commit and the branch together and plays nothing. PRACTICE=1 SMALL=2: practice seeds. REMOTE=...: another place to push to (the try of this script).
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/braver
export W="${W:-$HOME/braver-exam}"
ROWS=$J/rows$([ -z "${PRACTICE:-}" ] || echo -practice)
mkdir -p "$W"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$W/pid" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "free.sh run"; }      # not a dead one that nobody buried, nor another with its number
fail() { echo "NOT STARTED: $*"; exit 1; }

push() (    # one at a time: the loop and the end of a share may meet
    flock 9
    python3 $J/braver.py pack > /dev/null 2>&1
    [ -d "$ROWS" ] && git add -f "$ROWS" && { git diff --cached --quiet -- "$ROWS" || git commit -qm "$1" -- "$ROWS"; }
    [ -z "${2:-}" ] || git commit -q --allow-empty -m "$2"
    for wait in 2 4 8 16 0; do
        git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && exit 0
        sleep $wait
    done
    say "the push didn't go through; the next one takes these rows along"
) 9> "$W/lock"

if [ "${1:-}" = look ]; then
    tail -n 5 "$W/steps.txt"; grep -h "WAITS" "$W/said.txt" 2>/dev/null | tail -n 3
    if runs; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 5 "$W/said.txt"; fi
    exit 0
fi

[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^[0-9]+/[0-9]+$ ]] || fail "MACHINE=3/18"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH

# The exam's commit and the machine's own branch in one history, without force. A branch that holds the commit already: the rows of before a lost container come along. Any other: older work, which often
# clashes with the exam's files. It stays in the history and nothing of it in the tree, so what plays is the commit to the letter.
join() {
    git merge-base --is-ancestor "$COMMIT" HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
    git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0       # a new branch
    ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
    if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD; then
        git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
    else
        git checkout -q --detach "$COMMIT" && git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"
    fi
}
[ "${1:-}" != join ] || { join; exit; }

if [ "${1:-}" != run ]; then
    ! runs || { echo "It runs already."; exit 0; }
    [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
    git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
    KIT="engine $J/braver.py $J/settings.json $J/free.sh docs/research/runs/exam/thinker/kit/kit.py docs/research/runs/exam/thinker/rented/play.py"
    join
    git diff --quiet "$COMMIT" HEAD -- $KIT || fail "the engine or the kit here isn't the one of $COMMIT"
    echo "$COMMIT" > "$W/commit"
    for old in "$HOME/thinker-exam"; do      # what the exams before have made. Every file is checked before it plays
        for x in cards B; do [ ! -d "$old/$x" ] || [ -e "$W/$x" ] || ln -s "$old/$x" "$W/$x"; done
    done
    python3 $J/braver.py files "$MACHINE" || fail "a file is another one than the exam's"
    AT=$W/$([ -z "${PRACTICE:-}" ] && echo rows || echo practice)       # what this machine pushed before a lost container isn't played again
    mkdir -p "$AT"
    for x in "$ROWS"/*.tar.xz; do [ ! -e "$x" ] || tar -xJf "$x" -C "$AT" --skip-old-files || fail "$x can't be unpacked"; done
    setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null &
    echo $! > "$W/pid"
    say "machine $MACHINE: started from $COMMIT"
    exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"
N="BRAVER EXAM, MACHINE ${MACHINE/\// OF }"
if [ -z "${BIN:-}" ] || [ -z "${PRACTICE:-}" ]; then
    unset BIN
    (cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks) || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
fi
(while sleep "${EVERY:-1200}"; do push "$N: rows, unread"; done) &
LOOP=$!
trap 'kill $LOOP 2>/dev/null' EXIT
if python3 $J/braver.py machine "$MACHINE"; then
    push "$N: rows, unread" "$N: ALL ITS ROWS ARE THERE"
    say "ITS SHARE IS DONE AND PUSHED. Now its second share"
    python3 $J/braver.py second "$MACHINE" && push "$N: rows, unread" "$N: ITS SECOND SHARE IS THERE TOO" && say "BOTH SHARES ARE DONE AND PUSHED"
else
    push "$N: rows, unread" "$N: DONE BUT FOR WHAT WAITS, see what free.sh look says"
    say "STOPPED BEFORE THE END. free.sh look says what waits; then the start line again"
fi
