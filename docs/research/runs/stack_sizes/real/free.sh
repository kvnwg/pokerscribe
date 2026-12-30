#!/bin/bash
# The real file at 50 and at 200 blinds, on one of N free machines: 4 cores, 15 GB of memory, 20 GB of free disk. $0. What it asks and how it is read: README.md here.
#   COMMIT=... MACHINE=3/18 BRANCH=claude/my-own FIVE=/path/five.bps CARDS=/path/k200 bash docs/research/runs/stack_sizes/real/free.sh
#                                                                      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/stack_sizes/real/free.sh look              what it is doing
# It builds the engine, checks FIVE against its sha256, trains two lab files at its depth (nobody has a file that practised there), plays its share, and pushes the rows UNREAD
# to BRANCH every 20 minutes. PRACTICE=1: tiny sizes, practice seeds, any file as FIVE, and the rows go into rows-practice/. NOPUSH=1: the rows stay here.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/stack_sizes/real
export W="${W:-$HOME/stack-sizes}"
ROWS=$J/rows$([ -z "${PRACTICE:-}" ] || echo -practice)
mkdir -p "$W"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" | grep -q "real/free.sh run"; }

if [ "${1:-}" = look ]; then
    tail -n 4 "$W/steps.txt"; ls "$W/rows" 2>/dev/null | grep -c 'json' | sed 's/$/ pieces are there/'
    if runs; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 5 "$W/said.txt"; fi
    exit 0
fi

[[ "${MACHINE:-}" =~ ^[0-9]+/[0-9]+$ ]] || fail "MACHINE=3/18"
[ -s "${FIVE:-}" ] || fail "FIVE=the strategy file, which isn't there"
[ -d "${CARDS:-}" ] || fail "CARDS=the folder of its 200 card groups, which isn't there"
if [ -z "${NOPUSH:-}" ]; then
    [[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
    [ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
fi
export MACHINE FIVE CARDS PRACTICE="${PRACTICE:-}"

pack() { mkdir -p "$ROWS" && tar -cJf "$ROWS/machine-${MACHINE%/*}.tar.xz" -C "$W" --exclude='*.part' --exclude='*.err' rows; }
push() (    # MESSAGE. One at a time
    flock 9
    pack || exit 1
    [ -z "${NOPUSH:-}" ] || exit 0
    for wait in 5 15 45 0; do
        git add -f "$ROWS/machine-${MACHINE%/*}.tar.xz" && { git diff --cached --quiet -- "$ROWS" || git commit -qm "$1" -- "$ROWS"; }
        [ -z "${2:-}" ] || [ "$(git log -1 --format=%s)" = "$1" ] || git commit -q --allow-empty -m "$1"
        git push -q origin "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && exit 0
        sleep "$wait"
    done
    say "the push didn't go through (see $W/push.txt); the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"

if [ "${1:-}" != run ]; then
    ! runs || { echo "It runs already."; exit 0; }
    if [ -z "${NOPUSH:-}" ]; then
        [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
        git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
        git merge-base --is-ancestor "$COMMIT" HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
        if git fetch -q origin "refs/heads/$BRANCH" 2>/dev/null && ! git merge-base --is-ancestor FETCH_HEAD HEAD; then
            # Older work on this branch stays in its history, and nothing of it in the tree. Rows of this very run, pushed before a lost container, come along.
            if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD || fail "the rows on $BRANCH and the ones here don't go together"
            else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
        fi
        git diff --quiet "$COMMIT" HEAD -- engine "$J/free.sh" "$J/real.py" || fail "the engine or the kit here isn't the one of $COMMIT"
        [ ! -s "$ROWS/machine-${MACHINE%/*}.tar.xz" ] || tar -xJf "$ROWS/machine-${MACHINE%/*}.tar.xz" -C "$W" --skip-old-files
    fi
    python3 $J/real.py check || fail "the line above says why"
    setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null &
    echo $! > "$W/pid"
    say "machine $MACHINE: started"
    exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"
N="STACK SIZES ON THE REAL FILE, ${PRACTICE:+PRACTICE, }MACHINE ${MACHINE/\// OF }"
if [ -z "${BIN:-}" ]; then
    LAB=engine/crates/blueprint/examples/hands_lab.rs        # the lab's trainer lives beside its page and is only lent to the engine
    mkdir -p "$(dirname $LAB)" && cp docs/research/runs/trainer_hands/programs/hands_lab.rs $LAB
    (cd engine && cargo build --release -p abstraction -p exam && cargo build --release -p exam --example forks && cargo build --release -p blueprint --example hands_lab)
    built=$?; rm -f $LAB
    [ $built = 0 ] || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
    export BIN=$PWD/${CARGO_TARGET_DIR:-engine/target}/release
    [ -z "${CARGO_TARGET_DIR:-}" ] || export BIN=$CARGO_TARGET_DIR/release
fi
(while sleep "${EVERY:-1200}"; do push "$N: rows, unread"; done) &
LOOP=$!
trap 'kill $LOOP 2>/dev/null' EXIT
if python3 $J/real.py play; then push "$N: ALL ITS ROWS ARE THERE" end; say "ALL ITS ROWS ARE THERE"
else push "$N: STOPPED, see what free.sh look says" end; say "STOPPED: $(tail -n 1 "$W/said.txt" | cut -c 1-200)"; exit 1; fi
