#!/bin/bash
# strong_tables.sh KIND FILE CARDS THEIRS ROOM UNTIL "ROUNDS" FORM...: forms of forms.txt among five copies of one strong stranger, rounds of 8 sessions of 300 hands, until the hour UNTIL (seconds since 1970).
# KIND: small (the bot with coarse cards) or second (a second training); THEIRS: its file and cards, FILE?tables=DIR. The seeds and sessions are those of strong_real.sh, so every row stands beside its rows.
# Every finished round is a whole CSV in $OUT/rows/ (OUT: ~/strong-FIRSTFORM), and the moves the council changed beside it.
set -u
D=$(cd "$(dirname "$0")" && pwd); K=$1; F="$2?tables=$3&read=never-all-in+near-all-in+tiny-first&map=1"; X="$4&map=1"; ROOM=$5; UNTIL=$6; ROUNDS=$7; shift 7; O=${OUT:-$HOME/strong-$1}; mkdir -p "$O/rows"
A=$(for n in "$@"; do awk -F'\t' -v n="$n" '$1 == n { print $2; found = 1 } END { exit !found }' "$D/forms.txt" || { echo "no form $n" >&2; exit 1; }; done | paste -sd,) || exit 1
[ "$(tr , '\n' <<< "$A" | grep -c .)" = $# ] || { echo "a form is missing"; exit 1; }
case $K in small) C=1320451;; second) C=1320452;; *) echo "which kind?"; exit 1;; esac
for r in $ROUNDS; do
  f=$O/rows/$K-$(printf %03d "$r"); [ -s "$f.csv" ] && continue
  [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$ROOM" --file "$F" --arms "$A" --table files --five "$X;$X;$X;$X;$X" --tables 0 --seed $C --first $((8 * r)) --sessions 8 --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" --moves "$f.moves" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $K round $r" >> "$O/steps.txt"; else echo "$(date -u +%T) $K round $r FAILED" >> "$O/steps.txt"; exit 1; fi
done
echo "$(date -u +%T) $K ended" >> "$O/steps.txt"
