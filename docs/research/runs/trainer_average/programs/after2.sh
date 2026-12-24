#!/bin/bash
# After after.sh: the longer discounts G and H (18M rounds each), against the stranger and A on the same deals as the others, and the attackers.
cd /root/run; M=main; P=18000000; q=/root/run/main; RES=/home/user/pokerscribe/docs/research/runs/trainer_average/results/k200; B=/root/lab-target/release; R="read=never-all-in+near-all-in"
PAIR=/home/user/pokerscribe/docs/research/runs/audit_2026_12_23/programs/x22/paired.py
say() { echo "$(date -u +%T) $*"; }
until grep -q "EF DONE\|training is gone" $M/ef.log; do sleep 3; done
attack() { $B/lbr6 --against "blueprint:$q/$2.bps?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads 4 --tables /root/abstraction/k200 --out $M/$1-$2.json --deal-rows $M/$1-$2.csv 2> $M/$1-$2.err || tail -c 300 $M/$1-$2.err; cp $M/$1-$2.json $RES/; }
for x in G H; do
  say "training $x"; $B/examples/stranger spec-$x.json $q/$x.bps $P > $M/train-$x.log 2>&1; tail -1 $M/train-$x.log; cp $M/train-$x.log $RES/train-$x.txt
  ./duel.sh $M/duel-$x.jsonl 1317392 400000 0 "$q/$x.bps:$q/Z.bps,$q/$x.bps:$q/A-$P.bps"; sed "s#$q/##g" $M/duel-$x.jsonl > $RES/duel-$x.jsonl; python3 -I read_duel.py $M/duel-$x.jsonl
  attack fcpa6 $x 100000 1317380 --play "blueprint:$q/Z.bps?$R" > /dev/null; python3 -I $PAIR $M/fcpa6-$x.csv $M/fcpa6-A.csv "fcpa6 wins, $x minus A" | tee $RES/fcpa6-$x.pair.json
  attack wide-t $x 6000 1317381 > /dev/null; python3 -I $PAIR $M/wide-t-$x.csv $M/wide-t-A.csv "wide-T wins, $x minus A" | tee $RES/wide-t-$x.pair.json
done
say "G AND H DONE"
