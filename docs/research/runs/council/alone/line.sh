#!/bin/bash
# line.sh KIND FILE CARDS ROOM UNTIL: the new trust rule at one weak table on a free machine, rounds of 8 sessions from round 49 downwards, until the hour UNTIL (seconds since 1970).
# The cards are those of the first rented job (sessions 70000 to 70399), so its rows stand beside these. Every finished round is a whole CSV in rows/.
set -u
K=$1; F="$2?tables=$3&read=never-all-in+near-all-in+tiny-first&map=1"; ROOM=$4; UNTIL=$5; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$HERE/rows"
B='salt=1&home=seat'; NEW='credit=60&copies=2&counts=now'; WAY='agree=off&bluffs=agree'; FIT='pull=1:1:0.03'
A="$B&pays=0.19&$NEW&$WAY&$FIT,$B&pays=0.19&$NEW&$WAY&$FIT&sure=0.999,$B&pays=0.19&$NEW&$WAY&$FIT&sure=0.99,$B&pays=0.19&$NEW&$WAY,$B&pays=0.06&$NEW,$B&pays=0.19&credit=30&copies=2&counts=now&$WAY&$FIT"
case $K in formula) C=1320422;; amateur) C=1320423;; learned) C=1320424;; gut) C=1320425;; folk) C=1320426;; *) echo "which kind?"; exit 1;; esac
T=1316671; [ "$K" = folk ] && T=1317849
for r in $(seq 49 -1 4); do
  f=$HERE/rows/$K-$(printf %02d "$r"); [ -s "$f.csv" ] && continue
  [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$ROOM" --file "$F" --arms "$A" --table "$K" --tables $T --seed $C --first $((70000 + 8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $K round $r" >> "$HERE/steps.txt"; else echo "$(date -u +%T) $K round $r FAILED" >> "$HERE/steps.txt"; exit 1; fi
done
echo "$(date -u +%T) $K line ended" >> "$HERE/steps.txt"
