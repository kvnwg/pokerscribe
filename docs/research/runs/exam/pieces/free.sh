#!/bin/bash
# The pieces' exam on one of N free machines: 4 cores, 15 GB of memory, 15 GB of free disk. $0. `pieces.py start COMMIT BRANCH ..` prints the text that says all this to the machine.
#   COMMIT=... MACHINE=3/18 BRANCHES="a b c .." bash docs/research/runs/exam/pieces/free.sh         starts it detached and comes back at once. The same line goes on after any stop. Its own branch is the third
#   bash docs/research/runs/exam/pieces/free.sh look                                                 what it is doing, and what waits
# ../told/free.sh with this folder's names, made by pieces.py. It builds the engine, checks every file against its sha256, plays its share, and pushes the rows UNREAD to BRANCH every 20 minutes. Then the headline, and then it helps: it
# looks at all branches, unread, and takes what is missing from whoever is furthest behind, until nothing is missing. `join` alone puts the commit and the branch together, `push TEXT` alone pushes. PRACTICE=1 SMALL=2: practice seeds. REMOTE=...: another place to push to (the try of this script).
# EXAM=safe: a second exam behind the first one, with settings-safe.json, rows-safe/ and ~/pieces-exam-safe. second.sh starts it, in a checkout of its own, and here it waits until the first one has ended.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/pieces
X=${EXAM:+-$EXAM}; [[ "$X" =~ ^(-[a-z0-9]+)?$ ]] && [ "$X" != -practice ] || { echo "NOT STARTED: EXAM=safe, a second exam's name: small letters and numbers"; exit 1; }
export W="${W:-$HOME/pieces-exam$X}"
ROWS=$J/rows$([ -z "${PRACTICE:-}" ] || echo -practice)$X
mkdir -p "$W"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -qE "free.sh (run${X:+|wait})"; }      # not a dead one that nobody buried, nor another with its number
fail() { echo "NOT STARTED: $*"; exit 1; }

# Of a second exam: is the first one still at it on this machine? Two at once don't fit into the memory. "at it": it runs; "over": its last word is there, or it never ran here; "dead": it stopped before its end.
F=${FIRST:-$HOME/pieces-exam}
first() {
    if [ -s "$F/pid" ] && [ -r "/proc/$(cat "$F/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$F/pid")/cmdline" 2>/dev/null | grep -q "free.sh run"; then echo "at it"
    elif [ ! -s "$F/pid" ] || tail -n 1 "$F/steps.txt" 2>/dev/null | grep -q "ALL IS PUSHED"; then echo over; else echo dead; fi
}

held() {    # does the branch really hold every row that is here?
    local x
    for x in "$ROWS"/*.tar.xz; do [ ! -e "$x" ] || [ "$(git hash-object "$x")" = "$(git rev-parse -q --verify "HEAD:$x")" ] || return 1; done
    [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>> "$W/push.txt" | cut -f 1)" = "$(git rev-parse HEAD)" ]
}

push() (    # MESSAGE [HEADLINE]. Good only if the branch holds the rows. One at a time: the loop and the end of a share may meet
    flock 9
    python3 $J/pieces.py pack > /dev/null 2>> "$W/push.txt" || { say "the rows couldn't be packed: $(tail -n 1 "$W/push.txt")"; exit 1; }
    for wait in 2 4 8 16 0; do
        ls "$ROWS"/*.tar.xz > /dev/null 2>&1 && git add -f "$ROWS"/*.tar.xz "$ROWS"/machine-*.json && { git diff --cached --quiet -- "$ROWS" || git commit -qm "$1" -- "$ROWS"; }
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
    if runs && [ -e "$W/waits" ]; then echo "It waits for the first exam on this machine."; elif runs; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 5 "$W/said.txt"; fi
    exit 0
fi

[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^[0-9]+/[0-9]+$ ]] || fail "MACHINE=3/18"
read -ra ALL <<< "${BRANCHES:-}"
[ "${#ALL[@]}" = "${MACHINE#*/}" ] && [ "${MACHINE%/*}" -ge 1 ] && [ "${MACHINE%/*}" -le "${#ALL[@]}" ] || fail "BRANCHES=\"...\" all ${MACHINE#*/} machines' branches in the order of their numbers, as the start text has them; here are ${#ALL[@]}"
OWN=${ALL[$((${MACHINE%/*} - 1))]}
[ "${BRANCH:=$OWN}" = "$OWN" ] && [ "$BRANCH" != main ] || fail "machine $MACHINE pushes to $OWN, and not to $BRANCH"
export COMMIT MACHINE BRANCH BRANCHES
N="PIECES' EXAM, ${EXAM:+$EXAM: }${PRACTICE:+PRACTICE, }MACHINE ${MACHINE/\// OF }"

# A second exam leaves the other exams' rows on the branch exactly as they were pushed: they are collected from there, and other machines may still be looking at them.
keep() {
    local x
    for x in $(git ls-tree -d --name-only FETCH_HEAD "$J/" | grep -E "^$J/rows"); do
        [ "$x" != "$ROWS" ] || continue
        git rm -rqf --ignore-unmatch -- "$x" && git checkout -q FETCH_HEAD -- "$x" || return 1
    done
    git diff --cached --quiet || git commit -q --amend --no-edit
}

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
        [ -z "$X" ] || keep || fail "the first exam's rows on $BRANCH couldn't be kept"
    fi
}
[ "${1:-}" != join ] || { join; exit; }
[ "${1:-}" != push ] || { push "$N: ${2:-rows}, unread"; exit; }

# A second exam that is started while the first one plays: it waits here, and touches nothing. If the first one died, its own line may bring it back within an hour.
if [ -n "$X" ] && [ "${1:-}" = wait ]; then
    echo $$ > "$W/pid"; dead=0
    while [ "$(first)" != over ]; do
        if [ "$(first)" = dead ]; then
            [ ! -e "$W/without" ] || break
            [ $dead != 0 ] || { dead=$(date +%s); say "THE FIRST EXAM STOPPED HERE BEFORE ITS END. Give its own start line again. In ${GRACE:-3600} seconds this one begins without it"; }
            [ $(($(date +%s) - dead)) -lt "${GRACE:-3600}" ] || { : > "$W/without"; break; }
        else dead=0; fi
        sleep "${AGAIN:-60}"
    done
    say "the first exam no longer plays here"; rm -f "$W/pid" "$W/waits"
    bash $J/free.sh || { say "NOT STARTED after the wait: $(tail -n 1 "$W/said.txt" | cut -c 1-200)"; exit 1; }
    exit 0
fi
if [ "${1:-}" != run ]; then
    ! runs || { echo "It runs already."; exit 0; }
    now=$(first)
    if [ -n "$X" ] && { [ "$now" = "at it" ] || [ "$now" = dead ] && [ ! -e "$W/without" ]; }; then
        : > "$W/waits"; setsid nohup bash $J/free.sh wait >> "$W/said.txt" 2>&1 < /dev/null &
        echo $! > "$W/pid"; say "machine $MACHINE: it waits until the first exam has ended here, and then it starts by itself"
        exit 0
    fi
    [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
    git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
    KIT="engine docs/research/runs/exam/told/told.py $J/pieces.py $J/settings$X.json $J/free.sh docs/research/runs/exam/braver/braver.py docs/research/runs/exam/thinker/kit/kit.py docs/research/runs/exam/thinker/rented/play.py"
    join
    git diff --quiet "$COMMIT" HEAD -- $KIT || fail "the engine or the kit here isn't the one of $COMMIT"
    echo "$COMMIT" > "$W/commit"
    for old in "$HOME/told-exam" ${X:+"$F"} "$HOME/braver-exam" "$HOME/thinker-exam"; do      # what the exams before have made. Every file is checked before it plays
        for x in cards B; do [ ! -d "$old/$x" ] || [ -e "$W/$x" ] || ln -s "$old/$x" "$W/$x"; done
    done
    python3 $J/pieces.py files "$MACHINE" || fail "the line above says why"
    AT=$W/$([ -z "${PRACTICE:-}" ] && echo rows || echo practice)$X       # what this machine pushed before a lost container isn't played again
    mkdir -p "$AT"
    for x in "$ROWS"/*.tar.xz; do [ ! -e "$x" ] || tar -xJf "$x" -C "$AT" --skip-old-files || fail "$x can't be unpacked"; done
    rm -f "$W/died.jsonl$X" "$W/playing.jsonl$X"       # what crashed is tried afresh
    setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null &
    echo $! > "$W/pid"
    say "machine $MACHINE: started from $COMMIT"
    exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"
if [ -z "${BIN:-}" ] || [ -z "${PRACTICE:-}" ]; then
    unset BIN
    (cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks && cargo build --release -p search --example whole_clock) || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
fi
(while sleep "${EVERY:-1200}"; do push "$N: rows, unread"; done) &
LOOP=$!
trap 'kill $LOOP 2>/dev/null' EXIT
python3 $J/pieces.py machine "$MACHINE"
case $? in
0)  last_push "$N: rows, unread" "$N: ALL ITS ROWS ARE THERE" && say "ITS SHARE IS DONE AND PUSHED. Now it helps" ;;
3)  say "A PIECE CRASHED TWICE: $(cat "$W/crashed.txt"). Now it helps"
    last_push "$N: rows, unread" "$N: A PART CRASHED, $(cat "$W/crashed.txt")" ;;
4)  say "ITS SHARE IS DONE BUT FOR WHAT WAITS FOR A FILE. The others take that. Now it helps"
    last_push "$N: rows, unread" "$N: DONE BUT FOR WHAT WAITS, see what free.sh look says" ;;
*)  last_push "$N: rows, unread" "$N: STOPPED, see what free.sh look says"
    say "STOPPED: $(tail -n 1 "$W/said.txt" 2>/dev/null | cut -c 1-200)"
    exit 1 ;;
esac
python3 $J/pieces.py help "$MACHINE"
case $? in
0)  last_push "$N: rows, unread" "$N: NOTHING IS MISSING" && say "NOTHING IS MISSING, AND ALL IS PUSHED" ;;
4)  last_push "$N: rows, unread" "$N: THROUGH, but something is missing that it can't play" && say "THROUGH, AND ALL IS PUSHED. Something is missing that this machine can't play" ;;
*)  last_push "$N: rows, unread" "$N: STOPPED WHILE HELPING, see what free.sh look says"
    say "STOPPED WHILE HELPING: $(tail -n 1 "$W/said.txt" 2>/dev/null | cut -c 1-200)"
    exit 1 ;;
esac
