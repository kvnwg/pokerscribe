#!/bin/bash
# dear.sh FILE CARDS ROOM OUT: the fifth plan at pays=0.28 on all the cards of ../fifth.sh (64 sessions a table), so that it can be laid beside B at 0.19, which has played them. The same command goes on after a stop.
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?} O=${4:?}; mkdir -p "$O"
A='salt=1&home=seat&agree=off&pays=0.28&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02&plans=file'
for b in 0 1 2 3 4 5 6 7; do for t in folk formula amateur learned; do f=$O/$t-0$b; [ -s $f.csv ] && continue
  W=1316671; case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659 W=1317849;; esac
  "$X" --file "$F" --arms "$A" --table $t --tables $W --seed $S --first $((8 * b)) --sessions 8 --hands 300 --price 60 --threads 4 --out $f.part > $f.txt 2>&1 && mv $f.part $f.csv; echo "$(date -u +%T) $t $b $?" >> $O/steps.txt; done; done; echo "$(date -u +%T) end" >> $O/steps.txt
