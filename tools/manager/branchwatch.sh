#!/bin/bash
# branchwatch.sh SECONDS: looks at every claude/ branch once in SECONDS and ends, which wakes the manager, as soon as a helper has written something
# that matters: a question, a request, a finished or failed test, an answer. Rows committed unread are only listed.
# It also ends after WAKE_AFTER seconds with whatever came, so nothing lies unread for long, and after 110 minutes in any case.
cd "$(dirname "$0")/../.." || exit 1
D=${MANAGER_STATE:-$HOME/.pokerscribe-manager}; mkdir -p "$D"; SEEN=$D/seen.txt; LOG=$D/branches.log; EVERY=${1:-60}; WAKE_AFTER=${WAKE_AFTER:-2400}
MINE=${MANAGER_BRANCH:-$(git branch --show-current)}; SINCE=${SINCE:-$(date -u -d '-6 hours' +%FT%TZ)}
LOUD='QUESTION|REQUEST|READY|PASSED|FAILED|FAILS|DONE|CLOSED|CONFIRMED|HOLE|READ:|READ,|YES|ANSWER|HOLDS|PROVEN|SAME ANSWERS|FIRST PAGE|VERDICT|NEEDED|STOP|BROKEN|ERROR|PROBLEM|WARNING|WINNER|LAUNCH|[Ww]hole|WHOLE|HELP|AGAIN|LAST WORD'
START=$(date +%s); NEWS=""
now() { timeout 50 git ls-remote origin 'refs/heads/claude/*' 2>/dev/null | sort -k2; }
[ -s "$SEEN" ] || now > "$SEEN"
while :; do
  N=$(now); [ -z "$N" ] && { sleep 15; continue; }
  HIT=""
  while read -r SHA REF; do
    B=${REF#refs/heads/}; [ "$B" = "$MINE" ] && continue
    OLD=$(awk -v r="$REF" '$2==r{print $1}' "$SEEN"); [ "$OLD" = "$SHA" ] && continue
    timeout 60 git fetch -q --filter=blob:none --shallow-since="$SINCE" origin "+$REF:refs/remotes/origin/$B" 2>/dev/null
    if [ -n "$OLD" ] && git cat-file -e "$OLD^{commit}" 2>/dev/null; then L=$(git log --no-merges --format='%cd %h %s' --date=format-local:%H:%M "$OLD..$SHA" 2>/dev/null | head -12)
    else L=$(git log -1 --format='%cd %h %s' --date=format-local:%H:%M "$SHA" 2>/dev/null); fi
    [ -z "$L" ] && L="(a merge or a rewrite, newest $SHA)"
    while IFS= read -r ONE; do
      LINE="${B#claude/}: $(echo "$ONE" | cut -c1-420)"; NEWS="$NEWS$LINE"$'\n'; echo "$LINE" >> "$LOG"
      echo "$ONE" | grep -Eq "$LOUD" && HIT=1
    done <<<"$L"
  done <<<"$N"
  echo "$N" > "$SEEN.new" && mv "$SEEN.new" "$SEEN"
  T=$(( $(date +%s) - START ))
  if [ -n "$HIT" ] || { [ -n "$NEWS" ] && [ $T -ge "$WAKE_AFTER" ]; } || [ $T -ge 6600 ]; then echo "$(date -u +%T) after $T seconds"; printf '%s' "$NEWS"; exit 0; fi
  sleep "$EVERY"
done
