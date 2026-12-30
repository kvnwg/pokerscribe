#!/bin/bash
# Part 3 of ../README.md: the real file on N free machines with 4 cores, 15 GB of memory, 15 GB of disk. $0. From the repository's root, with the machine's own number and branch:
#   C=<the commit>; git fetch -q origin $C && git checkout -q --detach $C && COMMIT=$C MACHINE=1/10 BRANCH=claude/my-own bash docs/research/runs/three_in/programs/real.sh
#   bash docs/research/runs/three_in/programs/real.sh look            what it is doing
# It comes back at once. After any stop the same line goes on: what lies in ~/three-in or was pushed isn't played again. It pushes its rows UNREAD every 20 minutes and a headline at the end.
# Files: ~/bots/five, ~/bots/second (small form), ~/bots/stranger, as in the exams; every sha256 is checked (real.py). FILE=, SECOND=, SMALL= and PRACTICE=1: a try on lab files, practice seeds, never counted.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
R=docs/research/runs/three_in; export W=${W:-$HOME/three-in}; mkdir -p "$W/bin" "$W/rows"
say() { echo "$(date -u +%FT%TZ) $*" >> "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" | grep -q "real.sh run"; }
if [ "${1:-}" = look ]; then
    tail -n 4 "$W/steps.txt"; if runs; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 4 "$W/said.txt"; fi; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit"
[[ "${MACHINE:-}" =~ ^[0-9]+/[0-9]+$ ]] || fail "MACHINE=1/10"
I=${MACHINE%/*} OF=${MACHINE#*/}; [ "$I" -ge 1 ] && [ "$I" -le "$OF" ] || fail "MACHINE=1/10"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch"
PACK=$R/real${PRACTICE:+-practice}/machine-$I-of-$OF.tar.xz
export COMMIT MACHINE BRANCH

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
    git diff --quiet "$COMMIT" HEAD -- engine $R/programs || fail "the engine or the programs aren't those of the commit"
    join || fail "branch $BRANCH can't be joined"
    [ ! -e "$PACK" ] || tar -xJf "$PACK" -C "$W/rows" --skip-old-files || fail "the pushed rows can't be unpacked"
    for old in "$HOME/braver-exam" "$HOME/thinker-exam"; do [ ! -d "$old/cards" ] || [ -e "$W/cards" ] || ln -s "$old/cards" "$W/cards"; done
    setsid nohup bash $R/programs/real.sh run >> "$W/said.txt" 2>&1 < /dev/null 9>&- &
    echo $! > "$W/pid"; say "machine $MACHINE started"; echo "Started. Look: bash $R/programs/real.sh look"; exit 0
fi

# --- the detached part ---
NAME="THREE IN, THE REAL FILE, ${PRACTICE:+PRACTICE, }MACHINE $I OF $OF"
[ -n "${PRACTICE:-}" ] && [ -x "$W/bin/forks" ] || { (cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks --example three_in) && cp engine/target/release/examples/{forks,three_in} "$W/bin/"; } || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
if [ -z "${FILE:-}" ]; then files=$(python3 $R/programs/real.py) || { say "A FILE IS MISSING OR ANOTHER ONE: see said.txt"; exit 1; }; eval "$files"; fi
(while sleep "${EVERY:-1200}"; do push "$NAME: rows, unread"; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
thinker() { echo "free:yardstick:two=off&before=0&many=${N:-1000/2000}/0$1@blueprint:$FILE"; }
export L=$W N=${N:-1000/2000} FILE; export ARMSET="$(thinker ''),$(thinker '&known=0.01')"

# How much there is on the real file (40,000 hands, the first machine), then the forks: 60,000 hands at `second`, 30,400 at `small` and 30,400 among copies, in pieces of 800 that go round the machines.
HANDS=40000 ROUNDS=75 COUNT=40 SIZE=1321148 SEED_second=1321153 SEED_small=1321154 SEED_copies=1321155
[ -z "${PRACTICE:-}" ] || { HANDS=2000 ROUNDS=2 COUNT=2 SIZE=1321176 SEED_second=1321177 SEED_small=1321178 SEED_copies=1321179; }
size=$W/rows/size.jsonl
if [ "$I" = 1 ] && [ ! -s "$size" ]; then
    "$W/bin/three_in" --file "blueprint:$FILE" --others "blueprint:$SECOND" --seed $SIZE --hands $HANDS --draws 8000 --threads 4 > "$size.new" && mv "$size.new" "$size" || say "the size row didn't end well"
fi
pieces=(); for ((k = 0; k < ROUNDS; k++)); do pieces+=("second $k"); [ $((k % 2)) = 1 ] || pieces+=("small $((k / 2))" "copies $((k / 2))"); done
bad=
for ((n = I - 1; n < ${#pieces[@]}; n += OF)); do
    read -r row k <<< "${pieces[n]}"; seed=SEED_$row
    case $row in second) table=strangers other=$SECOND;; small) table=strangers other=$SMALL;; copies) table=copies other=$FILE;; esac
    OUT=$W/rows/$row SEED=${!seed} OTHER=$other bash $R/programs/play.sh "$table:$((k * COUNT)):$COUNT" || bad="$bad $row:$k"
    say "$row, piece $k"
done
if [ -z "$bad" ]; then push "$NAME: ALL ITS ROWS ARE THERE" end && say "DONE AND PUSHED"; else push "$NAME: STOPPED AT$bad" end; say "STOPPED AT$bad"; exit 1; fi
