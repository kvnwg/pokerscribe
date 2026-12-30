#!/bin/bash
# look.sh FIRST_ROUND LAST_ROUND: rounds of 8 sessions a kind, on the cards of the rented forms
F="$HOME/bots/five/small.bps?tables=$HOME/abstraction/k200&read=never-all-in+near-all-in+tiny-first&map=1"; B='salt=1&home=seat'
A="$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03,$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree,$B&pays=0.06&credit=60&copies=2&counts=now,$B&pays=0.19&credit=30&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03"
mkdir -p ~/alone/rows; for r in $(seq $1 $2); do i=0; for k in formula amateur learned gut folk; do c=$((1320422 + i)); i=$((i + 1)); f=~/alone/rows/$k-$(printf %02d $r); [ -s $f.csv ] && continue
  ~/copies-target/release/examples/room --file "$F" --arms "$A" --table $k --tables $([ $k = folk ] && echo 1317849 || echo 1316671) --seed $c --first $((70000 + 8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out $f.part > $f.txt 2>&1 && mv $f.part $f.csv && echo "$(date -u +%T) $k $r" >> ~/alone/steps.txt || echo "$(date -u +%T) $k $r FAILED" >> ~/alone/steps.txt; done; done; echo "$(date -u +%T) through" >> ~/alone/steps.txt
