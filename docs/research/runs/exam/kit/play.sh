#!/bin/bash
# THE NEXT EXAM (README.md) on one of N free machines: 4 cores, 15 GB of memory. $0. `kit.py line COMMIT BRANCH ..` prints the one line for the machines' list (../../queue/README.md):
#   COMMIT=... MACHINE=3/17 BRANCH=claude/my-own BRANCHES="claude/a claude/b claude/my-own .." [WHERE="bot=1,2 second=3,4"] bash docs/research/runs/exam/kit/play.sh
#                                                            starts it detached and comes back at once. The same line goes on after any stop, a new container too
#   bash docs/research/runs/exam/kit/play.sh look | stop      what it is doing: "It runs" while it does, "ALL ITS ROWS ARE THERE" once the exam is over and they are pushed | stops it: at most the piece in play is lost
# It runs from a tree that holds COMMIT to the letter and touches nothing else there: a push lays its files on top of what BRANCH holds. It builds the engine, holds every file against its sha256, and then two programs run side by side:
# `kit.py play` plays piece after piece and pushes each, unread; `kit.py watch` gives a sign of life every 15 minutes, and on one machine joins the rows after each round and says what goes on. They run twice: for the practice
# (KIT_STAGE=practice, folder $W/first), at whose end the collector closes the exam or says why it can't, and then for the exam itself.
# The try: PRACTICE=1 SETTINGS=... (and BIN=..., REMOTE=..., PAUSE, EVERY, LATE, DEAD, PATIENCE in seconds).
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/kit; export PYTHONDONTWRITEBYTECODE=1 KIT_STAGE=
NAME=$(python3 -c 'import json, os, sys; print(json.load(open(os.environ.get("SETTINGS") or sys.argv[1], encoding="utf-8"))["exam"])' $J/settings.json)
W=${KIT_W:-$HOME/exam-kit/$NAME}; export W KIT_W=$W; mkdir -p "$W"      # KIT_W and not W: the queue's own W is still set when it asks for a look
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "kit/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt" 2>/dev/null; echo "now $(date -u +%H:%M) UTC"
  if runs; then echo "It runs."; elif [ -e "$W/pushed" ]; then echo "ALL ITS ROWS ARE THERE$(cat "$W/pushed")"; else echo "IT DOESN'T RUN: the start line again."; fi; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0
fi
read -ra ALL <<< "${BRANCHES:-}"; MACHINE=${MACHINE:-${N:-0}/${#ALL[@]}}; COMMIT=${COMMIT:-$(git rev-parse HEAD)}
[[ "$COMMIT" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the line"
[[ "$MACHINE" =~ ^([0-9]+)/([0-9]+)$ ]] && I=${BASH_REMATCH[1]} && [ "$I" -ge 1 ] && [ "$I" -le "${#ALL[@]}" ] && [ "${BASH_REMATCH[2]}" = "${#ALL[@]}" ] || fail "MACHINE=3/17 and BRANCHES=\"...\" with all machines' own branches, in the order of their numbers"
OWN=${ALL[$((I - 1))]}; BRANCH=${BRANCH:-$OWN}
[ "$BRANCH" = "$OWN" ] && [ "$BRANCH" != main ] || fail "the line says that machine $I pushes to $OWN, and this one may push to $BRANCH: the line needs its branch"
export COMMIT MACHINE BRANCH BRANCHES WHERE="${WHERE:-}"; ROWS=$J/rows/$NAME${PRACTICE:+-try}

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/exam-tree $COMMIT; and the line from there"
  heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH") || fail "the branch $BRANCH can't be asked for"
  [ -z "$heads" ] || git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" || fail "the branch $BRANCH can't be fetched"
  back() {      # FOLDER ITS_ROWS ON_THE_BRANCH: what this machine pushed before a lost container isn't played again
    rm -f "${1:?}/pushed" "$1/died.jsonl" "$1/playing.jsonl" "$1/cannot.json"      # what crashed is tried afresh, and a file that wasn't here may have come
    mkdir -p "$1/$2" "$1/packed"
    [ -z "$heads" ] || for x in $(git ls-tree --name-only FETCH_HEAD "$3/"); do [ -e "$1/packed/${x##*/}" ] || git show "FETCH_HEAD:$x" > "$1/packed/${x##*/}" || fail "$x can't be read"; done
    for x in "$1"/packed/*.tar.xz; do [ ! -e "$x" ] || tar -xJf "$x" -C "$1/$2" --skip-old-files || fail "$x can't be unpacked"; done
  }
  back "$W/first" practice "$ROWS-first"; back "$W" "$([ -z "${PRACTICE:-}" ] && echo rows || echo practice)" "$ROWS"
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  for _ in $(seq 50); do runs && break; sleep 0.2; done      # whoever looks right after this line sees it run
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"
stop() { say "STOPPED: $*"; python3 $J/kit.py push "$MACHINE" "STOPPED, $*"; exit 1; }
if [ -z "${BIN:-}" ] || [ -z "${PRACTICE:-}" ]; then
  unset BIN
  (cd engine && cargo build -q --release -p abstraction -p outside && cargo build -q --release -p exam --example forks --example whole_clock) || stop "the engine didn't build"
fi
half() {
  (until python3 $J/kit.py watch "$MACHINE"; do say "the watch ended with an error and begins again: $(tail -n 1 "$W/said.txt" | cut -c 1-150)"; sleep "${PAUSE:-60}"; done) & WATCH=$!
  for try in 1 2 3; do
    python3 $J/kit.py play "$MACHINE"; code=$?
    [ $code != 0 ] && [ $code != 3 ] && [ $try != 3 ] || break      # an odd error, a full disk say: twice more
    say "the player ended with an error and begins again: $(tail -n 1 "$W/said.txt" | cut -c 1-150)"; sleep "${PAUSE:-60}"
  done
  [ $code = 0 ] || { kill $(pgrep -P $WATCH) $WATCH 2>/dev/null; stop "$(tail -n 1 "$W/said.txt" | cut -c 22-200)"; }
  wait $WATCH
}
done_() { for _ in $(seq 60); do python3 $J/kit.py push "$MACHINE" "$1" && { echo "$2" > "$W/pushed"; say "DONE AND PUSHED"; exit 0; }; sleep "${PAUSE:-60}"; done; }
why=$(python3 $J/kit.py ready "$MACHINE" 2>&1) || stop "$(tail -n 1 <<< "$why" | cut -c 1-200)"
[ -z "$why" ] || say "$(tr '\n' ' ' <<< "$why")"
export KIT_STAGE=practice; half
how=$(KIT_STAGE='' python3 $J/kit.py closed); code=$?; say "$how"
case $code in
  0) export KIT_STAGE=; half; done_ "ALL ITS ROWS ARE THERE" ", and the exam is over.";;
  4) done_ "ALL ITS PRACTICE ROWS ARE THERE. $how" ". The practice's alone: $how";;      # the exam wouldn't be fair: no counted hand is dealt
  *) stop "the practice ended, and nobody knows how";;
esac
say "NOT PUSHED for an hour. The rows are here in $W: the line again, before this container is gone"; exit 1
