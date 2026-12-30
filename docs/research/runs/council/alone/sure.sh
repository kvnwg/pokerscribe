#!/bin/bash
# sure.sh TABLE SEED FIRST SESSIONS THREADS: how sure the council was, at every open decision, that everybody still in isn't one of us, and what its choice was worth
F="$HOME/bots/five/small.bps?tables=$HOME/abstraction/k200&read=never-all-in+near-all-in+tiny-first&map=1"; B='salt=1&home=seat'
A="$B&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&log=on"; C=$HOME/abstraction; mkdir -p ~/alone/sure2; o=~/alone/sure2/$1-$3
case $1 in small) X="$HOME/bots/stranger/strategy.bps?tables=$C/k10&map=1"; T="files --five $X;$X;$X;$X;$X --tables 0";; second) X="$HOME/bots/second/strategy.bps?tables=$C/k200-second&map=1"; T="files --five $X;$X;$X;$X;$X --tables 0";;
folk) T="folk --tables 1317849";; *) T="$1 --tables 1316671";; esac
~/alone/room26 --file "$F" --arms "$A" --table $T --seed $2 --first $3 --sessions $4 --hands 300 --price 60 --threads $5 --out $o.csv --log $o.log > $o.txt 2>&1; echo "$1 $3 $? $(date -u +%T)" >> ~/alone/sure2/steps.txt
