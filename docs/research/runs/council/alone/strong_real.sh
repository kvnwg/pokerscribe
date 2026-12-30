#!/bin/bash
# strong_real.sh FIRST_ROUND LAST_ROUND: five strong strangers at the table, rounds of 8 sessions; the forms beside today's council and the plain file
F="$HOME/bots/five/small.bps?tables=$HOME/abstraction/k200&read=never-all-in+near-all-in+tiny-first&map=1"; B='salt=1&home=seat'
A="$B&pays=0.06&credit=7.5,$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03,$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree,$B&pays=0.06&credit=60&copies=2&counts=now"
C=$HOME/abstraction
mkdir -p ~/alone/strong; for r in $(seq $1 $2); do i=0; for k in small second; do c=$((1320451 + i)); i=$((i + 1)); [ $k = second ] && [ ! -s $C/k200-second/flop.abs ] && continue; f=~/alone/strong/$k-$(printf %02d $r); [ -s $f.csv ] && continue
  [ $k = second ] && X="$HOME/bots/second/strategy.bps?tables=$C/k200-second&map=1" || X="$HOME/bots/stranger/strategy.bps?tables=$C/k10&map=1"
  ~/copies-target/release/examples/room --file "$F" --arms "$A" --table files --five "$X;$X;$X;$X;$X" --tables 0 --seed $c --first $((8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out $f.part --moves $f.moves > $f.txt 2>&1 && mv $f.part $f.csv && echo "$(date -u +%T) $k $r" >> ~/alone/steps.txt || echo "$(date -u +%T) $k $r FAILED" >> ~/alone/steps.txt; done; done; echo "$(date -u +%T) strong through" >> ~/alone/steps.txt
