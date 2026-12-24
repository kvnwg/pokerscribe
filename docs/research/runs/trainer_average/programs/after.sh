#!/bin/bash
# After the matches at 18M: the price of B and C, the stranger Z, the matches against it, the attackers, one match with the project's own evaluator.
cd /root/run; M=main; P=18000000; q=/root/run/main; RES=/home/user/pokerscribe/docs/research/runs/trainer_average/results/k200; B=/root/lab-target/release; R="read=never-all-in+near-all-in"
say() { echo "$(date -u +%T) $*"; }
until grep -q "== $P" $M/auto.log && ! pgrep -f run/auto.sh > /dev/null; do sleep 3; [ -e $M/stop-after ] && exit; done
touch $M/go-$P; sleep 5; until ! pgrep -f "average_lab train" > /dev/null; do sleep 2; done
say "speed A, B"; $B/examples/average_lab speed spec-speed.json A,B 2000000 30 8 > $M/speed-ab.jsonl 2> $M/speed.err; cp $M/speed-ab.jsonl $RES/; python3 -I read_speed.py $M/speed-ab.jsonl
say "stranger"; $B/examples/stranger spec-stranger.json $q/Z.bps 64000000 > $M/stranger.log 2>&1; tail -1 $M/stranger.log; cp $M/stranger.log $RES/stranger.txt
./duel.sh $M/duel-Z.jsonl 1317392 400000 0 "$q/A-$P.bps:$q/Z.bps,$q/B-$P.bps:$q/Z.bps,$q/C-$P.bps:$q/Z.bps,$q/L-$P.bps:$q/Z.bps"; sed "s#$q/##g" $M/duel-Z.jsonl > $RES/duel-Z.jsonl
say "against the stranger"; python3 -I read_duel.py $M/duel-Z.jsonl
attack() { $B/lbr6 --against "blueprint:$q/$2-$P.bps?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads 4 --tables /root/abstraction/k200 --out $M/$1-$2.json --deal-rows $M/$1-$2.csv 2> $M/$1-$2.err || tail -c 300 $M/$1-$2.err; cp $M/$1-$2.json $RES/; }
PAIR=/home/user/pokerscribe/docs/research/runs/audit_2026_12_23/programs/x22/paired.py
for x in A C L; do say "fcpa6 $x"; attack fcpa6 $x 100000 1317380 --play "blueprint:$q/Z.bps?$R" > /dev/null; done
for x in C L; do python3 -I $PAIR $M/fcpa6-$x.csv $M/fcpa6-A.csv "fcpa6 wins, $x minus A" | tee $RES/fcpa6-$x.pair.json; done
for x in A C L; do say "wide-T $x"; attack wide-t $x 6000 1317381 > /dev/null; done
for x in C L; do python3 -I $PAIR $M/wide-t-$x.csv $M/wide-t-A.csv "wide-T wins, $x minus A" | tee $RES/wide-t-$x.pair.json; done
say "project's evaluator"; $B/blueprint table-match --strategies "$q/C-$P.bps?$R,$q/A-$P.bps?$R" --deals 800000 --seed 1317376 --threads 4 --aivat off --map on > $M/match-CA.json 2> $M/match.err; cp $M/match-CA.json $RES/; head -c 700 $M/match-CA.json
say "ALL DONE"
