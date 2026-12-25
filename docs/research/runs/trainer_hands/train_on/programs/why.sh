#!/bin/bash
# why.sh : after the reading failed its third rule: does fcpa6 win more from any file of a short new-way training, or only from one that started from a strategy file? An explanation, no second try. $0, 4 threads. Goes on where it stopped.
# Part 1: c of each of the four trainings again (same seed and settings; its file was deleted), and fcpa6 against it on the reading's own deals.
# Part 2: one more X, seed 1,317,681, with its real numbers kept: b and d after 1.5M, 3M and 4.5M rounds, c after 1.5M and 4.5M; the edge among strangers and fcpa6 for each, on the same deals.
set -uo pipefail
cd /root/on; O=why; L=$O/lab; mkdir -p $L; T=./train_on2 S=spec6.json SH=shape6.csv B=/root/hands-target/release R="read=never-all-in+near-all-in" STR=S20.bps
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
step() { local f=$O/$1; shift; [ -s $f ] && return; "$@" > $L/one 2> $L/one.err && mv $L/one $f && log "$(basename $f) done" || { log "$(basename $f) FAILED: $(tail -c 300 $L/one.err)"; exit 1; }; }
attack() { step fcpa6-$1.txt $B/lbr6 --against "blueprint:$2?$R" --settings fcpa6 --play "blueprint:$STR?$R" --deals 100000 --seed $3 --players 6 --threads 4 --out $L/fcpa6-$1.json --deal-rows $O/fcpa6-$1.csv; }
i=0; for s in 1317641 1317651 1317661 1317671; do i=$((i + 1))
  step c$i.txt $T first $S 128 $((s + 2)) 1500000 $L/c$i; rm -f $L/c$i.num; attack c$i $L/c$i.bps $((s + 6)); rm -f $L/c$i.bps
done
s=1317681
step x.txt $T first $S one $s 60000000 $L/x
step stored.txt python3 fillin.py like_b $L/x.bps $L/x.num 0 $L/X.bps $SH
[ -s $O/b.txt ] || { python3 fillin.py scale $L/x.num 14 $L/b0.num; LEGS=3 step b.txt $T on $S $L/b0.num 128 $((s + 3)) 4500000 0.001 $L/b; rm -f $L/b0.num; }
step hold.txt $T hold $S $L/X.bps 128 $((s + 1)) 150000 $L/hold.num
[ -s $O/d.txt ] || { step filled.txt python3 fillin.py use $L/X.bps $L/hold.num 10 table.npy $L/d0.num $SH $L/x.num; LEGS=3 step d.txt $T on $S $L/d0.num 128 $((s + 3)) 4350000 0.001 $L/d; rm -f $L/d0.num; }
step cs.txt $T first $S 128 $((s + 2)) 1500000 $L/cs; step cl.txt $T first $S 128 $((s + 2)) 4500000 $L/cl; rm -f $L/cs.num $L/cl.num
ls -la $L > $O/files.txt; F=$(cd $L && ls *.bps | grep -v "^x.bps" | sed 's/.bps$//')
for x in $F; do for i in 0 1 2 3; do echo "$x $i"; done; done | xargs -P 4 -L 1 sh -c "[ -s $O/duel-\$0.\$1.json ] || { $B/examples/vec_lab duel --spec $S --rows rows20.bin --second /root/abstraction/k20s \
  --second-rows rows20s.bin --pairs \"$L/\$0.bps:$STR@2\" --deals 100000 --from \$((\$1 * 100000)) --seed $((s + 4)) --each $L/duel-\$0 > $L/duel.\$0.\$1 2> $L/duel.\$0.\$1.err && mv $L/duel.\$0.\$1 $O/duel-\$0.\$1.json; }"
for x in $F; do attack $x $L/$x.bps $((s + 6)); done
log "why finished"
