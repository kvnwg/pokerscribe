#!/bin/bash
# One machine of the exam of `four-flopturn` (four_machines.json, ../FOUR.md "Start"), from nothing to its pushed rows. From the repository, with the machine's number and its own branch:
#   git fetch -q origin claude/exam-thinker-1 && git show FETCH_HEAD:docs/research/runs/exam/thinker/kit/four.sh > ~/four.sh && bash ~/four.sh 3 claude/its-own-branch
# It goes on by itself behind the terminal: it builds, makes the card tables, waits until the exam is closed (the commit "FOUR'S EXAM: CLOSED ..." on claude/exam-thinker-1) and until the
# files are there, plays, packs every part UNREAD and pushes the rows to the machine's own branch, every two hours and at the end. The same command goes on after a stop.
# Its log is ~/four-exam.txt, and the last line there is "MACHINE 3: ALL DONE". It can be given hours before the start.
# REHEARSE=commit: four sessions a part on practice seeds, from that commit, pushed to REMOTE (a folder). Nothing of it counts.
set -uo pipefail
N=${1:-}; BR=${2:-}; LOG=~/four-exam${REHEARSE:+-rehearsal}.txt
REPO=$(git rev-parse --show-toplevel) || exit 1
[ -n "$BR" ] || BR=$(git -C "$REPO" rev-parse --abbrev-ref HEAD)
case "$N:$BR" in :*|*:|*:main|*:master|*:HEAD|*:claude/exam-thinker-1) echo "bash $0 NUMBER claude/its-own-branch (not main)"; exit 1;; esac
if [ -z "${INSIDE:-}" ]; then
  pgrep -f "four.sh $N $BR inside" > /dev/null && { echo "it runs already: tail $LOG"; exit 0; }
  cd "$REPO" && INSIDE=1 setsid nohup bash "$0" "$N" "$BR" inside >> "$LOG" 2>&1 < /dev/null &
  sleep 2; echo "machine $N works by itself. tail -3 $LOG"; exit 0
fi
unset PRACTICE SMALL SETTINGS BIN SHARE PART MACHINE CARDS LEFT_OUT LATE FETCH T WORD
OF=claude/exam-thinker-1; REMOTE=${REMOTE:-origin}; TREE=~/four-exam; KIT=docs/research/runs/exam/thinker/kit; ROWS=rows-FOUR
export EXAM=FOUR W=~/four-exam-rows
if [ -n "${REHEARSE:-}" ]; then TREE=$TREE-rehearsal W=$W-rehearsal ROWS=rows-practice-FOUR PRACTICE=1 SMALL=${SESSIONS:-4}; export PRACTICE SMALL; fi
PUSH=$TREE-push
say() { echo "$(date -u +%H:%M) MACHINE $N: $*"; }
mkdir -p ~/thinker-exam/cards "$W"; ln -sfn ~/thinker-exam/cards "$W/cards"; [ -d ~/thinker-exam/B ] && ln -sfn ~/thinker-exam/B "$W/B"

closed() {      # the commit that everybody plays from. Once found it stays, whatever comes later
  [ -s "$W/closed" ] && { cat "$W/closed"; return; }
  if [ -n "${REHEARSE:-}" ]; then echo "$REHEARSE" > "$W/closed"; else
    git -C "$REPO" fetch -q origin "+refs/heads/$OF:refs/remotes/origin/$OF" || return
    git -C "$REPO" log -300 --format="%H %s" "origin/$OF" | sed -n "s/^\([0-9a-f]*\) FOUR'S EXAM: CLOSED.*/\1/p" | head -1 > "$W/closed"
  fi
  cat "$W/closed"
}
at() {          # the tree that plays, at this commit
  if [ -d "$TREE" ]; then [ "$(git -C "$TREE" rev-parse HEAD)" = "$1" ] || git -C "$TREE" checkout -q --detach "$1"; else git -C "$REPO" worktree add -q --detach "$TREE" "$1"; fi && cd "$TREE"
}
push() {        # what is packed so far, unread, on the machine's own branch
  [ -d "$TREE/$KIT/$ROWS" ] || return 0
  local try
  for try in 1 2 3 4 5; do
    if git -C "$REPO" ls-remote --exit-code "$REMOTE" "refs/heads/$BR" > /dev/null; then
      git -C "$REPO" fetch -q "$REMOTE" "+refs/heads/$BR:refs/four/there" || { sleep $((try * 20)); continue; }
      [ -d "$PUSH" ] || git -C "$REPO" worktree add -q --detach "$PUSH" refs/four/there
      git -C "$PUSH" merge -q --no-edit refs/four/there || { git -C "$PUSH" merge --abort; say "the branch $BR can't be merged: push $PUSH by hand"; return 1; }
    else
      [ -d "$PUSH" ] || git -C "$REPO" worktree add -q --detach "$PUSH" "$C"
    fi
    mkdir -p "$PUSH/$KIT/$ROWS" && cp "$TREE/$KIT/$ROWS"/*.tar.xz "$PUSH/$KIT/$ROWS/"
    git -C "$PUSH" add "$KIT/$ROWS" && { git -C "$PUSH" diff --cached --quiet || git -C "$PUSH" commit -q -m "$1" ${SIGN:+-m "$SIGN"}; }
    git -C "$PUSH" push -q "$REMOTE" "HEAD:refs/heads/$BR" && { say "pushed to $BR: $1"; return 0; }
    sleep $((try * 20))
  done
  say "the push doesn't go through: the rows are committed in $PUSH"; return 1
}

C=$(closed)
if [ -z "$C" ]; then
  say "the exam isn't closed yet: building and card tables first"
  at "$(git -C "$REPO" rev-parse "origin/$OF")" || exit 1
  CARDS=$(python3 $KIT/deal_four.py files "$N" | cut -d' ' -f1 | grep -v '^bot$' | tr '\n' ' ') bash $KIT/kit.sh && say "READY, waits for the word"
  until C=$(closed); [ -n "$C" ]; do sleep 60; done
fi
git -C "$REPO" cat-file -e "$C" && at "$C" || { say "the commit $C isn't here"; exit 1; }
plays=$(python3 $KIT/deal_four.py line "$N") && [ -n "$plays" ] || { say "there is no such number"; exit 1; }
say "plays from $C: $(echo "$plays" | tr '\n' ',')"
last=$(date +%s)
for round in $(seq 1 150); do
  over=""
  while read -r part share <&3; do
    [ -e "$W/$part.$share.done" ] && continue
    if SHARE=$share PART=$part bash $KIT/kit.sh; then touch "$W/$part.$share.done"; else over="$over $part"; fi
    if [ $(($(date +%s) - last)) -gt 7200 ]; then push "FOUR'S EXAM, machine $N: rows so far, unread"; last=$(date +%s); fi
  done 3<<< "$plays"
  [ -n "$over" ] || break
  say "not played yet:$over. Tries again in 5 minutes"; sleep 300
done
[ -z "$over" ] || { push "FOUR'S EXAM, machine $N: rows so far, unread. MISSING:$over"; say "DONE BUT FOR$over"; exit 1; }
push "FOUR'S EXAM, machine $N: ALL DONE, unread" && say "ALL DONE"
