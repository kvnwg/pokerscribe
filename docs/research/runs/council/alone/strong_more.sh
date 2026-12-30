#!/bin/bash
# strong2.sh ROUNDS...: five strong strangers, rounds of 8 sessions; today's council, the likely choice with the usual and with a stricter line, and the same without fitted models
F="$HOME/bots/five/small.bps?tables=$HOME/abstraction/k200&read=never-all-in+near-all-in+tiny-first&map=1"; B='salt=1&home=seat'; W="$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree"
A="$B&pays=0.06&credit=7.5,$W&pull=1:1:0.03,$W&pull=1:1:0.03&sure=0.999,$W"; C=$HOME/abstraction; mkdir -p ~/alone/strong
for r in "$@"; do for k in small second; do f=~/alone/strong/$k-$(printf %02d $r); [ -s $f.csv ] && continue
  [ $k = small ] && { c=1320451; X="$HOME/bots/stranger/strategy.bps?tables=$C/k10&map=1"; } || { c=1320452; X="$HOME/bots/second/strategy.bps?tables=$C/k200-second&map=1"; }
  ~/alone/room27 --file "$F" --arms "$A" --table files --five "$X;$X;$X;$X;$X" --tables 0 --seed $c --first $((8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out $f.part --moves $f.moves > $f.txt 2>&1 && mv $f.part $f.csv && echo "$(date -u +%T) $k $r" >> ~/alone/strong/steps.txt
done; done
