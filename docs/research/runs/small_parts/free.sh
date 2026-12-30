#!/bin/bash
# The small parts with the new council (README.md) on one of N free machines: 4 cores, 15 GB of memory, 8 GB of free disk. $0.
#   COMMIT=... MACHINE=3/9 BRANCH=claude/my-own FORMS=lent-rise-0.02 bash docs/research/runs/small_parts/free.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/small_parts/free.sh look                                                                   what it is doing, and what waits
# FORMS: the council's forms that are asked, joined by +. It builds the engine, holds every file against its sha256, plays its share and pushes the rows UNREAD to BRANCH every 15 minutes.
# The try: PRACTICE=1 SMALL=1 (practice cards, sessions a table), REMOTE=... another place to push to, BIN=... programs that are built already.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/small_parts
export W="${W:-$HOME/small-parts-rows}"
ROWS=$J/rows$([ -z "${PRACTICE:-}" ] || echo -practice); AT=$W/$([ -z "${PRACTICE:-}" ] && echo rows || echo practice); mkdir -p "$AT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "small_parts/free.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; grep "WAITS\|FAILED" "$W/steps.txt" | tail -n 2; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start line"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/9"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH FORMS="${FORMS:-}"

# Our commit and the machine's own branch in one history, without force. What plays is the commit to the letter: older work of the branch stays in the history and out of the tree.
join() {
  git merge-base --is-ancestor "$COMMIT" HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
  ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
  # A branch that only holds the commit in its history (the machine that wrote this kit) is older work too: its own tree has to have the kit.
  if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD && git diff --quiet "$COMMIT" FETCH_HEAD -- $J/free.sh $J/small.py engine; then
    git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
  else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
}
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  mkdir -p $ROWS; f=$ROWS/machine-$M-of-$N.tar.xz
  ls "$AT"/*.jsonl > /dev/null 2>&1 || [ "${2:-}" != loop ] || exit 0
  tar -C "$AT" --exclude='*.new' --exclude='*.err' --sort=name --mtime=@0 --owner=0 --group=0 -cJf "$W/rows.part" . 2>> "$W/push.txt" && mv "$W/rows.part" $f || { say "the rows couldn't be packed"; exit 1; }
  for wait in 2 4 8 16 0; do
    git add -f $f; git commit -qm "$1" --allow-empty -- $f 2>> "$W/push.txt"
    git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$(git rev-parse HEAD)" ] && [ "$(git hash-object $f)" = "$(git rev-parse -q --verify "HEAD:$f")" ] && exit 0
    (join) >> "$W/push.txt" 2>&1; sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  python3 $J/small.py names > /dev/null || fail "FORMS=... what the start line says"
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew
  rm -f "$W/over" "$W/end.txt"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/small.py $J/free.sh docs/research/runs/exam/braver/settings.json docs/research/runs/exam/thinker/kit/kit.py docs/research/runs/council/alone/forms.txt || fail "the programs here aren't those of $COMMIT"
  [ ! -s "$AT/forms" ] || [ "$(cat "$AT/forms")" = "$FORMS $N" ] || fail "$AT holds the share for $(cat "$AT/forms"), not for $FORMS $N"
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$AT" --skip-old-files || fail "the rows of before can't be unpacked"
  echo "$FORMS $N" > "$AT/forms"; git -C . rev-parse "$COMMIT:engine" > "$AT/engine"
  mkdir -p "$W/cards"      # what the exams before have made. Every file and every set of cards is checked before it plays
  for old in "$HOME/braver-exam" "$HOME/thinker-exam"; do
    [ ! -d "$old/B" ] || [ -e "$W/B" ] || ln -s "$(readlink -f "$old/B")" "$W/B"
    for x in "$old"/cards/*; do [ ! -d "$x" ] || [ -e "$W/cards/${x##*/}" ] || ln -s "$(readlink -f "$x")" "$W/cards/${x##*/}"; done
  done
  setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE, $FORMS: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; NAME="SMALL PARTS, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${BIN:-}" ] || [ -z "${PRACTICE:-}" ]; then
  unset BIN; (cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks --example council_river) || stop "the engine didn't build"
fi
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
python3 $J/small.py machine "$MACHINE" || stop "$(tail -n 1 "$W/said.txt" | cut -c 1-150)"
E=$(cat "$W/end.txt"); touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE${E:+, $E}" && { say "DONE AND PUSHED${E:+, $E}"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
