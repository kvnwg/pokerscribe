#!/bin/bash
# forks.sh BIN WHO(next|safe) TABLE FIRST COUNT HANDS THREADS: the exam's own ruler and names, on the lab file, without the mend. `lean` is the stranger at the mixed table.
# FILES: the folder with the two lab files and their search tables, and the two builds of `forks`.
S=${FILES:?}; cd "$S"
FILE="$S/lab/mwi-1.bps"; O="read=never-all-in+near-all-in+tiny-first&map=1"; F="$FILE?tables=$S/lab/k60&$O"; L="blueprint:$S/lab2/lean-1.bps?tables=$S/lab2/k30&read=never-all-in+near-all-in&map=1"
C="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"
R="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
case $who in next) W="rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off" ;; safe) W="rise=0.02&ahead=12:2&trust=10:0.15" ;; esac
NEW="both:hands=posterior@river:council:$F&$C&$W|over:$R&unless=lost@blueprint:$F"; OLD="both:council:$F&$C&rise=0.02|over:$R@blueprint:$F"
P="--players 1316671"; parts=1326; case $t in mixed) T="mixed:2:formula:$L" parts=4 ;; folk) T=folk:still P="--players 1317849" ;; *) T=$t ;; esac
out=$bin-$who-$t-$4
./$bin --plain "blueprint:$F" --arms "apart:$NEW than $OLD" --seed 1320327 --table "$T" $P --first $4 --count $5 --hands $6 --pairs 20 --own-parts $parts --whole-from 10 --ways own --detail 1 --threads $7 > $out.jsonl 2> $out.txt < /dev/null
echo "$(date -u +%T) $out $?" >> forks-steps.txt
