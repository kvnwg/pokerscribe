#!/bin/bash
# surer.sh KIND FIRST_ROUND LAST_ROUND THREADS: the likely choice with a surer line (0.99, 0.999, 0.9999) beside the usual one (0.95), on the cards of the first looks
F="$HOME/bots/five/small.bps?tables=$HOME/abstraction/k200&read=never-all-in+near-all-in+tiny-first&map=1"; B='salt=1&home=seat'; W="$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03"
A="$B&pays=0.06&credit=7.5,$W,$W&sure=0.99,$W&sure=0.999,$W&sure=0.9999"; C=$HOME/abstraction; k=$1; p=0; mkdir -p ~/alone/surer
case $k in small) c=1320451; X="$HOME/bots/stranger/strategy.bps?tables=$C/k10&map=1"; T=(files --five "$X;$X;$X;$X;$X" --tables 0);; second) c=1320452; X="$HOME/bots/second/strategy.bps?tables=$C/k200-second&map=1"; T=(files --five "$X;$X;$X;$X;$X" --tables 0);;
folk) p=70000; c=1320426; T=(folk --tables 1317849);; *) p=70000; c=$(case $k in formula) echo 1320422;; amateur) echo 1320423;; learned) echo 1320424;; gut) echo 1320425;; esac); T=($k --tables 1316671);; esac
for r in $(seq $2 $3); do f=~/alone/surer/$k-$(printf %02d $r); [ -s $f.csv ] && continue
~/alone/room27 --file "$F" --arms "$A" --table "${T[@]}" --seed $c --first $((p + 8 * r)) --sessions 8 --hands 300 --price 60 --threads $4 --out $f.part --moves $f.moves > $f.txt 2>&1 && mv $f.part $f.csv && echo "$(date -u +%T) $k $r" >> ~/alone/surer/steps.txt; done
