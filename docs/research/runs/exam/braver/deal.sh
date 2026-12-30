#!/bin/bash
# The braver exam's rest, dealt out while it is played. Each machine looks once a minute into `deal.txt` on the manager's branch and plays what stands behind its own branch's name.
#   BRANCH=claude/my-own bash deal.sh          from inside the exam's checkout. Detached, comes back at once; the same line goes on after a stop
#   bash deal.sh look
# A line of deal.txt:  claude/my-own LEAVE part:first-last part:first-last ...      LEAVE: a row file. As soon as it is there, what runs now (free.sh or help.sh) is left, and the pieces are played.
# "-" for LEAVE: only when what runs now has ended by itself. New pieces may be added at any time; what is done isn't played again. The word END ends it.
# Nothing of the exam changes: the same commit, programs, files and numbers (`braver.py free`). A session that two machines played has to be the same in both, and the reader checks that.
set -uo pipefail
SELF=$(realpath "$0"); cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/braver; EXAM=17f17437f45745dc765785031f38c23fdc10beff; FROM=${FROM:-claude/gifted-hypatia-gvgjrh}
[ -s $J/free.sh ] || { echo "NOT STARTED: this isn't the exam's checkout"; exit 1; }
# free.sh's own ways of saying, packing and pushing, to the letter
eval "$(awk '/^(held|push|last_push|join)\(\)/ {on=1} on || /^(export W=|ROWS=|mkdir -p "\$W"|say\(\)|runs\(\)|fail\(\))/ {print} on && (/^}/ || /^\) 9>/) {on=0}' $J/free.sh)"
export COMMIT=$EXAM BRANCH FROM; N="BRAVER EXAM, DEALT OUT"
is() { [ -s "$W/$1" ] && tr '\0' ' ' 2>/dev/null < "/proc/$(cat "$W/$1")/cmdline" | grep -q "$2 run"; } 2>/dev/null
if [ "${1:-}" = look ]; then
    tail -n 6 "$W/steps.txt"
    if is deal.pid deal.sh; then echo "It runs."; else echo "IT DOESN'T RUN. If the last line isn't its end: the start line again."; tail -n 4 "$W/said.txt"; fi
    exit 0
fi
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=claude/my-own"
if [ "${1:-}" != run ]; then
    ! is deal.pid deal.sh || { echo "It runs already."; exit 0; }
    git diff --quiet $EXAM HEAD -- engine $J/braver.py $J/settings.json $J/free.sh docs/research/runs/exam/thinker/kit/kit.py docs/research/runs/exam/thinker/rented/play.py || fail "the engine or the kit here isn't the exam's"
    [ -x engine/target/release/examples/forks ] || fail "the exam's programs aren't built here"
    setsid nohup bash "$SELF" run >> "$W/said.txt" 2>&1 < /dev/null &
    echo $! > "$W/deal.pid"
    say "the deal: it looks for its line on $FROM"
    exit 0
fi
mine() { git fetch -q --no-write-fetch-head origin "+refs/heads/$FROM:refs/deal/from" 2>/dev/null; git show "refs/deal/from:$J/deal.txt" 2>/dev/null | awk -v b="$BRANCH" '$1 == b {$1 = ""; print; exit}'; }
touch "$W/dealt.txt"; free=; LOOP=
for _ in $(seq 1 "${ROUNDS:-300}"); do
    read -r leave pieces <<< "$(mine)"
    if [ -n "${leave:-}" ] && [ -z "$free" ]; then      # what runs now is left at the row file, or has ended
        if [ "$leave" != - ] && [ -s "$W/rows/$leave" ]; then
            for x in pid:free.sh help.pid:help.sh; do is ${x%:*} ${x#*:} && { kill -- "-$(cat "$W/${x%:*}")"; say "$leave is there: ${x#*:} is left"; }; done; sleep 2; free=1
        elif ! is pid free.sh && ! is help.pid help.sh; then free=1; fi
        [ -z "$free" ] || { (while sleep "${EVERY:-600}"; do push "$N: rows, unread"; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT; }
    fi
    did=
    if [ -n "$free" ]; then
        for x in $pieces; do
            [ "$x" != END ] || { last_push "$N: rows, unread" "$N: MACHINE THROUGH"; say "THE DEAL IS OVER"; exit 0; }
            grep -qx -- "$x" "$W/dealt.txt" && continue
            if SHARE=${x#*:} python3 $J/braver.py free "${x%%:*}"; then echo "$x" >> "$W/dealt.txt"; say "$x: done"; did=1
            else last_push "$N: rows, unread" "$N: STOPPED AT $x"; say "STOPPED AT $x: $(tail -n 1 "$W/said.txt" | cut -c 1-200)"; exit 1; fi
            break      # the line may have changed meanwhile
        done
        [ -z "$did" ] || push "$N: rows, unread"
    fi
    [ -n "$did" ] || sleep "${LOOK:-60}"
done
last_push "$N: rows, unread" "$N: NOBODY SAID END"
