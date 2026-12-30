#!/bin/bash
# play.sh KIND FILE CARDS ROOM UNTIL FORM...: forms of forms.txt at one weak table on a free machine, rounds of 8 sessions from round 49 downwards, until the hour UNTIL (seconds since 1970).
# The cards are those of the first rented job (sessions 70000 to 70399), so every row stands beside its rows and those of line.sh and safer/line.sh.
# Every finished round is a whole CSV in $OUT/rows/ (OUT: ~/alone-NAME, NAME the first form). FROM=26: begin at round 26, for a second machine at the same table.
set -u
D=$(cd "$(dirname "$0")" && pwd); K=$1; F="$2?tables=$3&read=never-all-in+near-all-in+tiny-first&map=1"; ROOM=$4; UNTIL=$5; shift 5; O=${OUT:-$HOME/alone-$1}; mkdir -p "$O/rows"
A=$(for n in "$@"; do awk -F'\t' -v n="$n" '$1 == n { print $2; found = 1 } END { exit !found }' "$D/forms.txt" || { echo "no form $n" >&2; exit 1; }; done | paste -sd,) || exit 1
[ "$(tr , '\n' <<< "$A" | grep -c .)" = $# ] || { echo "a form is missing"; exit 1; }
case $K in formula) C=1320422;; amateur) C=1320423;; learned) C=1320424;; gut) C=1320425;; folk) C=1320426;; *) echo "which kind?"; exit 1;; esac
T=1316671; [ "$K" = folk ] && T=1317849
for r in $(seq "${FROM:-49}" -1 4); do
  f=$O/rows/$K-$(printf %02d "$r"); [ -s "$f.csv" ] && continue
  [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$ROOM" --file "$F" --arms "$A" --table "$K" --tables $T --seed $C --first $((70000 + 8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $K round $r" >> "$O/steps.txt"; else echo "$(date -u +%T) $K round $r FAILED" >> "$O/steps.txt"; exit 1; fi
done
echo "$(date -u +%T) $K ended" >> "$O/steps.txt"
