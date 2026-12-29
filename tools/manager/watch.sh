#!/bin/bash
# watch.sh: every 3 minutes: open pull requests (a new one, a failed check), what lies ready with nobody on it (tools/waiting.py --short), and the clock's rings
# (rings.txt in the state folder: "HH:MM text", UTC, each line once a day). It ends, which wakes the manager, on any of these, or after 105 minutes.
# KNOWN: pull requests that are left open on purpose.
cd "$(dirname "$0")/../.." || exit 1
D=${MANAGER_STATE:-$HOME/.pokerscribe-manager}; mkdir -p "$D"; touch "$D/rings.txt" "$D/rung.txt" "$D/told.txt"
R=${REPOSITORY:-kvnwg/pokerscribe}; KNOWN=${KNOWN:-239 164 156}; START=$(date +%s)
while :; do
  OUT=""
  while IFS=$'\t' read -r N SHA TITLE; do
    [ -z "$N" ] && continue; case " $KNOWN " in *" $N "*) continue;; esac
    grep -qx "pr $N" "$D/told.txt" || { OUT="$OUT"$'\n'"open pull request $N: $TITLE"; echo "pr $N" >> "$D/told.txt"; }
    BAD=$(timeout 40 gh api "repos/$R/commits/$SHA/check-runs?per_page=100" --jq '.check_runs[]|select(.status=="completed" and .conclusion!="success" and .conclusion!="skipped" and .conclusion!="neutral")|.name' 2>/dev/null)
    [ -n "$BAD" ] && ! grep -qx "bad $SHA" "$D/told.txt" && { OUT="$OUT"$'\n'"pull request $N: failed checks: $BAD"; echo "bad $SHA" >> "$D/told.txt"; }
  done <<<"$(timeout 40 gh api "repos/$R/pulls?state=open&per_page=50" --jq '.[]|[.number,.head.sha,.title[0:90]]|@tsv' 2>/dev/null)"
  NOW=$(date -u +%H:%M)
  while IFS= read -r L; do
    [ -z "$L" ] && continue
    [[ "$NOW" < "${L%% *}" ]] || grep -Fxq "$(date -u +%F) $L" "$D/rung.txt" || { OUT="$OUT"$'\n'"RING $L"; echo "$(date -u +%F) $L" >> "$D/rung.txt"; }
  done < "$D/rings.txt"
  IDLE=$(timeout 20 python3 tools/waiting.py --short 2>/dev/null | cut -c1-400); MARK="idle $(echo "$IDLE" | md5sum | cut -c1-12)"
  [ -n "$IDLE" ] && ! grep -Fxq "$MARK" "$D/told.txt" && { OUT="$OUT"$'\n'"READY AND NOBODY ON IT:"$'\n'"$IDLE"; echo "$MARK" >> "$D/told.txt"; }
  [ -n "$OUT" ] && { echo "$NOW$OUT"; exit 0; }
  [ $(($(date +%s) - START)) -ge 6300 ] && { echo "$NOW nothing new for 105 minutes: start me again"; exit 0; }
  sleep 180
done
