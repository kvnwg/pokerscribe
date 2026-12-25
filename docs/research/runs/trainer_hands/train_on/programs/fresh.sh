#!/bin/bash
# fresh.sh NAME SEED WEAKSEED : one fresh training of the reading (README.md) and everything read from it. Six players, today's tree, 20 card groups, 4 threads. $0. Goes on where it stopped.
# Needs in this folder: train_on2 (train_on.rs, built), fillin.py, spec6.json, shape6.csv, table.npy (what regrets look like: learned at three players with 200 groups), S20.bps (the stranger), rows20.bin, rows20s.bin.
set -uo pipefail
cd /root/on; N=$1 SEED=$2 WEAK=$3; X=${X:-60000000} M=${M:-1500000} K=${K:-150000} F=14 W=0.001; T=./train_on2 S=spec6.json SH=shape6.csv; O=r6/$N; L=$O/lab; mkdir -p $L
B=/root/hands-target/release R="read=never-all-in+near-all-in" STR=S20.bps V=/root/hands-target/release/examples/vec_lab
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
step() { local f=$O/$1; shift; [ -s $f ] && return; "$@" > $L/one 2> $L/one.err && mv $L/one $f && log "$(basename $f) done" || { log "$(basename $f) FAILED: $(tail -c 300 $L/one.err)"; exit 1; }; }
trained() { [ -s $O/$1 ]; }
# a. X: the old way, one hand a deal. X.bps in 255ths, its holes are what training never met; H.bps without the least met situations as well, 5.5% of the decisions met in training
step a.txt $T first $S one $SEED $X $L/x
step stored.txt python3 fillin.py like_b $L/x.bps $L/x.num 0 $L/X.bps $SH
step harder.txt python3 fillin.py like_b $L/x.bps $L/x.num 0.055 $L/H.bps $SH
# b. X's real numbers, M rounds more
trained b.txt || python3 fillin.py scale $L/x.num $F $L/b0.num; step b.txt $T on $S $L/b0.num 128 $((SEED + 3)) $M $W $L/b; rm -f $L/b0.num
# c. from nothing, M rounds
step c.txt $T first $S 128 $((SEED + 2)) $M $L/c; rm -f $L/c.num
# d. from X.bps alone: a hold of K rounds, the table, M - K rounds; h. the same from H.bps
for d in d:X h:H; do n=${d%%:*} f=${d##*:}
  step $n-hold.txt $T hold $S $L/$f.bps 128 $((SEED + 1)) $K $L/$n-hold.num
  trained $n.txt || step $n-filled.txt python3 fillin.py use $L/$f.bps $L/$n-hold.num $((M / K)) table.npy $L/$n-0.num $SH $L/x.num
  step $n.txt $T on $S $L/$n-0.num 128 $((SEED + 3)) $((M - K)) $W $L/$n; rm -f $L/$n-0.num $L/$n-hold.num
done
rm -f $L/x.num $L/x.bps; ln -sf b-$W.bps $L/B.bps; ln -sf c.bps $L/C.bps; ln -sf d-$W.bps $L/D.bps; ln -sf h-$W.bps $L/Dh.bps
# among strangers: exact, the same deals for every file
DUEL=${DUEL:-400000}; for x in X B C D Dh; do for i in 0 1 2 3; do echo "$x $i"; done; done | xargs -P 4 -L 1 sh -c "[ -s $O/duel-\$0.\$1.json ] || { $V duel --spec $S --rows rows20.bin --second /root/abstraction/k20s \
  --second-rows rows20s.bin --pairs \"$L/\$0.bps:$STR@2\" --deals $((DUEL / 4)) --from \$((\$1 * $((DUEL / 4)))) --seed $((SEED + 4)) --each $L/duel-\$0 > $L/duel.\$0.\$1 2> $L/duel.\$0.\$1.err && mv $L/duel.\$0.\$1 $O/duel-\$0.\$1.json; }"
step among.txt python3 -I read6.py $L duel-X duel-B duel-C duel-D duel-Dh; cat $O/among.txt
match() { for l in 0,1,1,1,1,1 1,0,0,0,0,0; do step $1-${l%%,*}.json $B/blueprint table-match --strategies "$2?$R,$3?$R" --lineup $l --deals ${DEALS:-3000000} --seed $((SEED + 5)) --threads 4 --aivat off --map on; done; }
match D-X $L/D.bps $L/X.bps; match D-C $L/D.bps $L/C.bps
seat() { step free-$1.json $B/examples/free_check --files "X=$L/X.bps,B=$L/B.bps,C=$L/C.bps,D=$L/D.bps,Dh=$L/Dh.bps" --tables /root/abstraction/k20 --at "$2" --seed $3 --sessions $4 --threads 4; }
for t in formula amateur learned; do seat $t $t $WEAK ${SESSIONS:-8000}; done
for x in X D Dh; do step fcpa6-$x.txt $B/lbr6 --against "blueprint:$L/$x.bps?$R" --settings fcpa6 --play "blueprint:$STR?$R" --deals ${FCPA:-100000} --seed $((SEED + 6)) --players 6 --threads 4 --out $L/fcpa6-$x.json --deal-rows $O/fcpa6-$x.csv; done
seat odd "odd:$L/X.bps" $((SEED + 7)) ${ODD:-4000}; seat minraise bots:minraise $((SEED + 8)) ${BOTS:-1500}; seat raise bots:raise $((SEED + 9)) ${BOTS:-1500}
log "$N finished"
