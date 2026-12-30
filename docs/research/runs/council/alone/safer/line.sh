#!/bin/bash
# line.sh KIND FILE CARDS ROOM UNTIL: three more forms of the new trust rule at one weak table on a free machine, rounds of 8 sessions from round 49 downwards, until the hour UNTIL
# (seconds since 1970). The same cards as ../line.sh, so the rows stand beside those. Every finished round is a whole CSV in ~/safer/rows/.
#   1 the credit is shared as well (`lent=1`)   2 and besides no extra bluffs and no extra calls (the safer way)   3 no extra bluffs, but the extra calls stay
set -u
K=$1; F="$2?tables=$3&read=never-all-in+near-all-in+tiny-first&map=1"; ROOM=$4; UNTIL=$5; O=${OUT:-$HOME/safer}; mkdir -p "$O/rows"
B='salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off'; FIT='pull=1:1:0.03'
A="$B&bluffs=agree&$FIT,$B&calls=off&bluffs=off&$FIT,$B&bluffs=off&$FIT"
case $K in formula) C=1320422;; amateur) C=1320423;; learned) C=1320424;; gut) C=1320425;; folk) C=1320426;; *) echo "which kind?"; exit 1;; esac
T=1316671; [ "$K" = folk ] && T=1317849
for r in $(seq 49 -1 4); do
  f=$O/rows/$K-$(printf %02d "$r"); [ -s "$f.csv" ] && continue
  [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$ROOM" --file "$F" --arms "$A" --table "$K" --tables $T --seed $C --first $((70000 + 8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $K round $r" >> "$O/steps.txt"; else echo "$(date -u +%T) $K round $r FAILED" >> "$O/steps.txt"; exit 1; fi
done
echo "$(date -u +%T) $K line ended" >> "$O/steps.txt"
