#!/bin/bash
# The two-player exam on one free machine (PLAN.md), $0. The same line goes on after a stop:  FILES=... OUT=... BIN=... PY=... BRANCH=... bash exam.sh
# Every 40 minutes the rows so far go to the branch, packed and unread. The first line of the last commit says how it ended.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D" && git rev-parse --show-toplevel); export FILES=${FILES:?} OUT=${OUT:?} BIN=${BIN:?} PY=${PY:?}; mkdir -p "$OUT" "$D/results"
say() { echo "$(date -u +%FT%TZ) $*" >> "$OUT/steps.txt"; }
push() ( # HEADLINE: the rows packed, and only this folder's results
  tar -cJf "$D/results/rows.part" -C "$OUT" --exclude='*.part' --exclude='*.err' --exclude='*.shelf' --exclude='push.txt' . && mv "$D/results/rows.part" "$D/results/rows.tar.xz"
  cd "$ROOT" || exit 1
  git add "$D/results/rows.tar.xz" && git commit -qm "$1" -m "$(printf 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01UoYu8qVpnuTb8rXHjAc8Qc')" -- "$D/results/rows.tar.xz"
  for wait in 0 5 15 45 60 60; do sleep $wait; git push -q origin "HEAD:refs/heads/${BRANCH:?}" && exit 0; done; exit 1
) >> "$OUT/push.txt" 2>&1
( while sleep 2400; do push "THE TWO-PLAYER EXAM plays: its rows so far, unread" || say "NOT PUSHED, the rows are here"; done ) & BEAT=$!
trap 'kill $BEAT 2>/dev/null' EXIT
python3 "$D/duel.py" play 2>> "$OUT/steps.txt" || python3 "$D/duel.py" play 2>> "$OUT/steps.txt"; CODE=$?
kill $BEAT 2>/dev/null
if [ $CODE = 0 ]; then push "THE TWO-PLAYER EXAM: ALL ITS ROWS ARE THERE, unread" && say "DONE AND PUSHED" || say "NOT PUSHED, the rows are here"
else push "FAILED: the two-player exam, $(python3 "$D/duel.py" left | wc -w) pieces are missing"; say "FAILED"; fi
