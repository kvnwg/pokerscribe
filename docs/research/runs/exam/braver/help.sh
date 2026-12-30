#!/bin/bash
# The braver exam, for a machine that is through with its own share. Its second share is its neighbour's, and where the neighbour is through too it plays only what is there already. So it stops that one
# and plays a piece of what a slower machine still owes.
#   BRANCH=claude/my-own PLAY="wide-t:280-399 check-bad:0-3333" bash help.sh        from inside the exam's checkout. Detached, comes back at once; the same line goes on after a stop
#   bash help.sh look
# Nothing of the exam changes: the same commit, programs, files and numbers (`braver.py free`). Its own share is finished first. A session that two machines played has to be the same in both, and the reader checks that.
set -uo pipefail
SELF=$(realpath "$0"); cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/braver; EXAM=17f17437f45745dc765785031f38c23fdc10beff
[ -s $J/free.sh ] || { echo "NOT STARTED: this isn't the exam's checkout"; exit 1; }
# free.sh's own ways of saying, packing and pushing, to the letter
eval "$(awk '/^(held|push|last_push|join)\(\)/ {on=1} on || /^(export W=|ROWS=|mkdir -p "\$W"|say\(\)|runs\(\)|fail\(\))/ {print} on && (/^}/ || /^\) 9>/) {on=0}' $J/free.sh)"
export COMMIT=$EXAM BRANCH PLAY; N="BRAVER EXAM, EXTRA SHARE"
alive() { [ -s "$W/help.pid" ] && tr '\0' ' ' < "/proc/$(cat "$W/help.pid")/cmdline" 2>/dev/null | grep -q "help.sh run"; }
if [ "${1:-}" = look ]; then
    tail -n 6 "$W/steps.txt"
    if alive; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 4 "$W/said.txt"; fi
    exit 0
fi
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] && [ -n "${PLAY:-}" ] || fail 'BRANCH=claude/my-own PLAY="part:first-last part:first-last"'
if [ "${1:-}" != run ]; then
    ! alive || { echo "It runs already."; exit 0; }
    git diff --quiet $EXAM HEAD -- engine $J/braver.py $J/settings.json $J/free.sh docs/research/runs/exam/thinker/kit/kit.py docs/research/runs/exam/thinker/rented/play.py || fail "the engine or the kit here isn't the exam's"
    [ -x engine/target/release/examples/forks ] || fail "the exam's programs aren't built here"
    setsid nohup bash "$SELF" run >> "$W/said.txt" 2>&1 < /dev/null &
    echo $! > "$W/help.pid"
    say "extra share: $PLAY"
    exit 0
fi
until ! runs || grep -q "ITS SHARE IS DONE AND PUSHED\|A PART CRASHED TWICE" "$W/steps.txt"; do sleep 5; done
if runs; then kill -- "-$(cat "$W/pid")"; sleep 3; say "its second share is stopped, the extra one begins"; fi
(while sleep "${EVERY:-600}"; do push "$N: rows, unread"; done) &
LOOP=$!
trap 'kill $LOOP 2>/dev/null' EXIT
bad=
for x in $PLAY; do SHARE=${x#*:} python3 $J/braver.py free "${x%%:*}" || bad="$bad $x"; done
if [ -z "$bad" ]; then
    last_push "$N: rows, unread" "$N: ALL OF IT IS THERE" && say "THE EXTRA SHARE IS DONE AND PUSHED"
else
    last_push "$N: rows, unread" "$N: STOPPED AT$bad"
    say "STOPPED AT$bad: $(tail -n 1 "$W/said.txt" | cut -c 1-200)"
fi
