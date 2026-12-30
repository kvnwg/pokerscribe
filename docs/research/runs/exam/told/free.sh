#!/bin/bash
# The told exam on one of N free machines: 4 cores, 15 GB of memory, 15 GB of free disk. $0. `told.py start N` prints the text that says all this to the machine.
#   COMMIT=... MACHINE=3/18 BRANCH=claude/my-own bash docs/research/runs/exam/told/free.sh        starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/exam/told/free.sh look                                                 what it is doing, and what waits
# It builds the engine, checks every file against its sha256, plays its share, and pushes the rows UNREAD to BRANCH every 20 minutes. Then the headline, and then a second share: its neighbour's,
# from the end backwards. `join` alone puts the commit and the branch together and plays nothing. PRACTICE=1 SMALL=2: practice seeds. REMOTE=...: another place to push to (the try of this script).
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/told
export W="${W:-$HOME/told-exam}"
ROWS=$J/rows$([ -z "${PRACTICE:-}" ] || echo -practice)
mkdir -p "$W"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "free.sh run"; }      # not a dead one that nobody buried, nor another with its number
fail() { echo "NOT STARTED: $*"; exit 1; }

held() {    # does the branch really hold every row that is here?
    local x
    for x in "$ROWS"/*.tar.xz; do [ ! -e "$x" ] || [ "$(git hash-object "$x")" = "$(git rev-parse -q --verify "HEAD:$x")" ] || return 1; done
    [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>> "$W/push.txt" | cut -f 1)" = "$(git rev-parse HEAD)" ]
}

push() (    # MESSAGE [HEADLINE]. Good only if the branch holds the rows. One at a time: the loop and the end of a share may meet
    flock 9
    python3 $J/told.py pack > /dev/null 2>> "$W/push.txt" || { say "the rows couldn't be packed: $(tail -n 1 "$W/push.txt")"; exit 1; }
    for wait in 2 4 8 16 0; do
        ls "$ROWS"/*.tar.xz > /dev/null 2>&1 && git add -f "$ROWS"/*.tar.xz && { git diff --cached --quiet -- "$ROWS" || git commit -qm "$1" -- "$ROWS"; }
        [ -z "${2:-}" ] || [ "$(git log -1 --format=%s)" = "$2" ] || git commit -q --allow-empty -m "$2"
        git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && held && exit 0
        (join) >> "$W/push.txt" 2>&1       # somebody else pushed to this branch: his commit comes along
        sleep $((wait * ${AGAIN:-60} / 60))
    done
    say "the push didn't go through; the rows are here, and the next one takes them along"
    exit 1
) 9> "$W/lock"

last_push() {    # MESSAGE HEADLINE. There is no next one after it, so it goes on for an hour
    push "$@" && return 0
    for _ in $(seq "${TRIES:-60}"); do sleep "${AGAIN:-60}"; push "$@" && return 0; done
    say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"
    return 1
}

if [ "${1:-}" = look ]; then
    tail -n 5 "$W/steps.txt"; grep -h "WAITS\|CRASHED" "$W/said.txt" 2>/dev/null | tail -n 3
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
        git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"
    fi
}
[ "${1:-}" != join ] || { join; exit; }

if [ "${1:-}" != run ]; then
    ! runs || { echo "It runs already."; exit 0; }
    [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
    git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
    KIT="engine $J/told.py $J/settings.json $J/free.sh docs/research/runs/exam/braver/braver.py docs/research/runs/exam/thinker/kit/kit.py docs/research/runs/exam/thinker/rented/play.py"
    join
    git diff --quiet "$COMMIT" HEAD -- $KIT || fail "the engine or the kit here isn't the one of $COMMIT"
    echo "$COMMIT" > "$W/commit"
    for old in "$HOME/braver-exam" "$HOME/thinker-exam"; do      # what the exams before have made. Every file is checked before it plays
        for x in cards B; do [ ! -d "$old/$x" ] || [ -e "$W/$x" ] || ln -s "$old/$x" "$W/$x"; done
    done
    python3 $J/told.py files "$MACHINE" || fail "the line above says why"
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
N="TOLD EXAM, ${PRACTICE:+PRACTICE, }MACHINE ${MACHINE/\// OF }"
if [ -z "${BIN:-}" ] || [ -z "${PRACTICE:-}" ]; then
    unset BIN
    (cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks) || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
fi
(while sleep "${EVERY:-1200}"; do push "$N: rows, unread"; done) &
LOOP=$!
trap 'kill $LOOP 2>/dev/null' EXIT
python3 $J/told.py machine "$MACHINE"
case $? in
0)  last_push "$N: rows, unread" "$N: ALL ITS ROWS ARE THERE" && say "ITS SHARE IS DONE AND PUSHED. Now its second share" ;;
3)  say "A PART CRASHED TWICE: $(cat "$W/crashed.txt"). Now its second share"
    last_push "$N: rows, unread" "$N: A PART CRASHED, $(cat "$W/crashed.txt")" ;;
4)  last_push "$N: rows, unread" "$N: DONE BUT FOR WHAT WAITS, see what free.sh look says"
    say "STOPPED BEFORE THE END. free.sh look says what waits; then the start line again"
    exit 1 ;;
*)  last_push "$N: rows, unread" "$N: STOPPED, see what free.sh look says"
    say "STOPPED: $(tail -n 1 "$W/said.txt" 2>/dev/null | cut -c 1-200)"
    exit 1 ;;
esac
python3 $J/told.py second "$MACHINE"
case $? in
0)  last_push "$N: rows, unread" "$N: ITS SECOND SHARE IS THERE TOO" && say "BOTH SHARES ARE DONE AND PUSHED" ;;
*)  last_push "$N: rows, unread" && say "ITS SECOND SHARE IS DONE AS FAR AS IT GOES, AND PUSHED" ;;
esac
