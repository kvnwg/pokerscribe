#!/bin/bash
# merger.sh PR...: squash-merges each pull request as soon as every check of its newest commit is green, one after another.
# It stops and says so when a check fails, when GitHub sees a conflict, or when the pull request was closed.
R=${REPOSITORY:-kvnwg/pokerscribe}
for PR in "$@"; do
  while :; do
    P=$(timeout 40 gh api "repos/$R/pulls/$PR" --jq '[.state,.merged,.head.sha,.mergeable_state]|@tsv' 2>/dev/null) || { sleep 20; continue; }
    read -r STATE MERGED SHA MS <<<"$P"
    [ "$MERGED" = true ] && { echo "$(date -u +%T) $PR is already merged"; break; }
    [ "$STATE" != open ] && { echo "$(date -u +%T) $PR is $STATE, not merged: STOP"; exit 1; }
    [ "$MS" = dirty ] && { echo "$(date -u +%T) $PR has a conflict with main: STOP"; exit 1; }
    RUNS=$(timeout 40 gh api "repos/$R/actions/runs?head_sha=$SHA&per_page=50" --jq '.workflow_runs[]|[.name,.status,(.conclusion//"-")]|@tsv' 2>/dev/null) || { sleep 20; continue; }
    CHECKS=$(timeout 40 gh api "repos/$R/commits/$SHA/check-runs?per_page=100" --jq '.check_runs[]|[.name,.status,(.conclusion//"-")]|@tsv' 2>/dev/null) || { sleep 20; continue; }
    BAD=$(echo "$CHECKS" | awk -F'\t' '$2=="completed" && $3!="success" && $3!="skipped" && $3!="neutral"')
    [ -n "$BAD" ] && { echo "$(date -u +%T) $PR: a check failed at ${SHA:0:9}: STOP"; echo "$BAD"; exit 1; }
    OPEN=$(echo "$CHECKS" | awk -F'\t' '$2!="completed"' | wc -l)
    RUNNING=$(echo "$RUNS" | awk -F'\t' '$2!="completed"' | wc -l)
    BOTH=$(echo "$RUNS" | awk -F'\t' '($1=="Python"||$1=="Rust") && $2=="completed" && $3=="success"{print $1}' | sort -u | wc -l)
    if [ "$BOTH" = 2 ] && [ "$RUNNING" = 0 ] && [ "$OPEN" = 0 ]; then
      if OUT=$(timeout 60 gh api -X PUT "repos/$R/pulls/$PR/merge" -f merge_method=squash -f sha="$SHA" --jq '[.merged,.sha,.message]|@tsv' 2>&1); then
        echo "$(date -u +%T) $PR: MERGED at head ${SHA:0:9}: $OUT"; break
      fi
      echo "$(date -u +%T) $PR: merging was refused: $OUT"; REFUSED=$((REFUSED + 1)); [ "$REFUSED" -ge 5 ] && exit 1
    fi
    sleep 25
  done
done
echo "Which waiting event came true with this? Mark it (python3 tools/waiting.py happened EVENT) and start what it frees."
