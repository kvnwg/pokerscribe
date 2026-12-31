#!/bin/bash
# The question of the files to carry (README.md) on one of up to nine machines: 4 cores, 15 GB of memory, 10 GB of free disk, about two hours. $0.
#   KEY=... COMMIT=... MACHINE=3/9 BRANCHES="claude/one claude/two ... claude/nine" bash docs/research/runs/council/carried_files/free.sh
#   bash docs/research/runs/council/carried_files/free.sh look      what it is doing
# BRANCHES: each machine's own branch, in the machines' order, the same line for all. This machine pushes to its own and only reads the others. The start line comes back at once; the same line goes on after any stop.
# Machine K looks for the strategy files that it holds (by sha256), builds the programs, trains school K (A to F; machines 7 to 9 train none), pushes its first pages, and plays its tables of the practice evenings with every school as it comes in.
# Rows are pushed UNREAD, at least every 15 minutes. After the choice: the same line with WHICH=counted plays the counted evenings of the set in picked.txt.
# KEY: 64 hex digits, the same for all, only inline in the start line and never in a file, commit, page, headline or log. This repository is public and a chosen school is a piece of our bot, so every piece of a
# school is locked with it before it is pushed (openssl, AES-256). Another KEY than this job's is refused. A kit of an older commit that still runs here is stopped and taken over; a school in training trains on.
# The try: PRACTICE=1 with MINUTES_EACH, SESSIONS, ONLY (the strangers' files it may see), LATE, BIN (programs that are built already), REMOTE. SCHOOL_AT: a folder where this machine's school is trained already or being trained.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/carried_files; export WHICH=${WHICH:-practice}; [ -z "${PRACTICE:-}" ] || export WHICH=try
export W="${W:-$HOME/files-to-carry}"; export OUT=$W/out; mkdir -p "$OUT/rows"; touch "$W/steps.txt"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "carried_files/free.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 5 "$W/steps.txt"; ls "$OUT/rows" | wc -l | sed 's/$/ files of rows/'; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([1-9])/([1-9])$ ]] && K=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$K" -le "$N" ] || fail "MACHINE=3/9"
read -ra ALL <<< "${BRANCHES:-}"; [ ${#ALL[@]} = "$N" ] && [ "$(printf '%s\n' "${ALL[@]}" | sort -u | wc -l)" = "$N" ] || fail "BRANCHES=\"...\" $N different branches, in the machines' order"
[[ "${KEY:-}" =~ ^[0-9a-f]{64}$ ]] || fail "KEY=... 64 hex digits, which came with the start line and stand in no page"
command -v openssl > /dev/null || fail "there is no openssl here"
export KEY; said=$(python3 $J/kit.py key) || fail "$said"
BRANCH=${ALL[$((K - 1))]}; [ "$BRANCH" != main ] || fail "main is nobody's own branch"
export COMMIT MACHINE BRANCHES K N BRANCH; ROWS=$J/rows/machine-$K-of-$N; SCHOOL=$(echo ABCDEF | cut -c "$K"); SCHOOL=${SCHOOL:+school$SCHOOL}; NAME="FILES TO CARRY, ${PRACTICE:+PRACTICE, }MACHINE $K OF $N"

# Our commit and the machine's own branch in one history, without force. What runs is the commit to the letter: older work of the branch stays in the history and out of the tree.
join() {
  git merge-base --is-ancestor "$COMMIT" HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
  ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
  # Before the start a branch without the kit's own programs in its tree is older work too, even if it knows the commit. Later its owner may have written on.
  if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD && { [ -n "${LATER_ON:-}" ] || git diff --quiet "$COMMIT" FETCH_HEAD -- $J/free.sh $J/kit.py $J/track.sh $J/schools.sh engine; }; then
    git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
  else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
}
push() ( # HEADLINE [loop]. Good only if the branch holds what is here. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  mkdir -p $ROWS; cp "$W/steps.txt" "$OUT/steps.txt"
  for wait in 2 4 8 16 0; do
    (cd "$OUT" && tar -c --exclude='*.part' --exclude='*.tar.xz*' .) | tar -x -C $ROWS; git add -f $ROWS; git commit -qm "$1" --allow-empty -- $ROWS 2>> "$W/push.txt"
    git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$(git rev-parse HEAD)" ] && exit 0
    (LATER_ON=1; join) >> "$W/push.txt" 2>&1; sleep $wait
  done
  say "the push didn't go through; everything is here, and the next one takes it along"; exit 1
) 9> "$W/lock"
[ "${1:-}" != push ] || { push "$2"; exit; }

if [ "${1:-}" != run ]; then
  if runs; then
    P=$(cat "$W/pid"); [ "$(tr '\0' '\n' < "/proc/$P/environ" | sed -n 's/^COMMIT=//p')" != "$COMMIT" ] || { echo "It runs already."; exit 0; }
    # An older kit: everything of it ends but the training and what hangs on it. Not in the middle of a push.
    exec 9> "$W/lock"; flock 9
    ps -s "$P" -o pid=,ppid=,args= | awk '{p[NR]=$1; q[NR]=$2; if ($0 ~ /schools\.sh/) keep[$1]=1} END {for (r=0; r<9; r++) for (i=1; i<=NR; i++) if (q[i] in keep) keep[p[i]]=1; for (i=1; i<=NR; i++) if (!(p[i] in keep)) print p[i]}' | xargs -r kill 2>/dev/null; exec 9>&-
    for _ in 1 2 3 4 5; do runs || break; sleep 1; done; ! runs || fail "the older kit doesn't stop"; say "an older kit was stopped and taken over"
  fi
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # what a stop left uncommitted: it is copied anew from $W
  rm -f "$W/over" "$W/end.txt"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/free.sh $J/kit.py $J/track.sh $J/schools.sh $J/trees.txt || fail "the programs here aren't those of $COMMIT"
  [ "$WHICH" != counted ] || [ -s $J/picked.txt ] || fail "nothing is picked in this commit"
  [ ! -d $ROWS ] || cp -rn $ROWS/. "$OUT/" 2>/dev/null       # a lost container: what the branch has is there again
  setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE, $WHICH: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; cd "$(git rev-parse --show-toplevel)" || exit 1
[ ! -d "$OUT/school" ] || grep -q '"locked with"' "$OUT/school/about.json" 2>/dev/null || rm -rf "$OUT/school"      # an older kit's, unlocked: packed anew
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
python3 $J/kit.py find || stop "the search for the files crashed"
push "$NAME: it holds $(cat "$OUT/has.txt")"
if [ -z "${BIN:-}" ] || [ -z "${PRACTICE:-}" ]; then
  (cd engine && cargo build -q --release -p abstraction --bins && cargo build -q --release -p blueprint --bins && cargo build -q --release -p council --example room --example practise) || stop "the engine didn't build"
  BIN=${CARGO_TARGET_DIR:-$PWD/engine/target}/release
fi
export BIN
if [ -n "$SCHOOL" ] && [ "$WHICH" != counted ] && [ ! -s "$OUT/school/about.json" ]; then
  T=${SCHOOL_AT:-$W/trained}; [ "$T" = "$W/trained" ] || ln -sfn "$T" "$W/trained"; rm -f "$OUT/failed.txt"; say "trains $SCHOOL"
  # Linux refuses one request that is larger than the memory, even if most of it is never touched (school B's table).
  [ "$(cat /proc/sys/vm/overcommit_memory 2>/dev/null)" = 1 ] || { echo 1 > /proc/sys/vm/overcommit_memory; } 2>/dev/null || say "large requests of memory stay refused here"
  if bash $J/schools.sh "$T" "$SCHOOL" && python3 $J/kit.py pack "$SCHOOL"; then push "$NAME: SCHOOL ${SCHOOL#school} IS THERE"
  else echo "$SCHOOL" > "$OUT/failed.txt"; say "$SCHOOL FAILED"; push "$NAME: SCHOOL ${SCHOOL#school} FAILED: $(tail -n 1 "$T/log" 2>/dev/null | cut -c 1-150)"; fi
fi
wrong=; for again in 1 2; do python3 $J/kit.py evenings && { wrong=; break; } || { wrong=$(tail -n 1 "$W/said.txt" | cut -c 1-150); say "CRASHED: $wrong"; sleep "${LATER:-60}"; }; done
E=$(cat "$W/end.txt" 2>/dev/null)${wrong:+ AND THEN IT CRASHED: $wrong}; say "it is over"; touch "$W/over"
[ "$WHICH" = counted ] && LAST="ITS COUNTED EVENINGS ARE THERE" || LAST="${SCHOOL:+SCHOOL ${SCHOOL#school} IS THERE, AND }ALL THE EVENINGS"
[ ! -e "$OUT/failed.txt" ] || LAST="ALL THE EVENINGS ARE THERE, WITHOUT SCHOOL ${SCHOOL#school}"
for _ in $(seq 60); do push "$NAME: $LAST${E:+, BUT: $E}" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. Everything is here in $W: the start line again, before this container is gone"; exit 1
