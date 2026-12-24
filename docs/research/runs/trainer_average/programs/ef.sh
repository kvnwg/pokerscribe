#!/bin/bash
# E (every hand in one round in four, weight t) and F (the dealt hand, weight t) beside their own A, seed 1317386: matches at 9M and 18M, the stranger, the attackers.
cd /root/run; M=main; q=/root/run/ef; RES=/home/user/pokerscribe/docs/research/runs/trainer_average/results/k200; B=/root/lab-target/release; R="read=never-all-in+near-all-in"
PAIR=/home/user/pokerscribe/docs/research/runs/audit_2026_12_23/programs/x22/paired.py
say() { echo "$(date -u +%T) $*"; }
until grep -q "ALL DONE" $M/after.log; do sleep 3; done
mkdir -p ef; say "training E and F"; nohup setsid $B/examples/average_lab train spec-EF.json ef 9000000,18000000 A,E,F > ef/log 2>&1 < /dev/null & sleep 5
for x in "9000000 1317389" "18000000 1317390"; do set -- $x; p=$1
  until [ -e ef/ready-$p ]; do sleep 2; pgrep -f "average_lab train spec-EF" > /dev/null || { say "E/F training is gone"; tail -3 ef/log; exit 1; }; done
  [ $p = 18000000 ] && { touch ef/go-$p; sleep 5; }
  ./duel.sh ef/duel-$p.jsonl $2 400000 0 "$q/E-$p.bps:$q/A-$p.bps,$q/F-$p.bps:$q/A-$p.bps"; sed "s#$q/##g" ef/duel-$p.jsonl > $RES/ef-duel-$p.jsonl; cp ef/log $RES/ef-training.jsonl
  say "E and F at $p"; python3 -I read_duel.py ef/duel-$p.jsonl
  [ $p = 18000000 ] || { rm -f ef/?-$p.bps; touch ef/go-$p; }
done
./duel.sh ef/duel-Z.jsonl 1317392 400000 0 "$q/A-$p.bps:/root/run/main/Z.bps,$q/E-$p.bps:/root/run/main/Z.bps,$q/F-$p.bps:/root/run/main/Z.bps"; sed "s#$q/##g; s#/root/run/main/##g" ef/duel-Z.jsonl > $RES/ef-duel-Z.jsonl
say "E and F against the stranger"; python3 -I read_duel.py ef/duel-Z.jsonl
attack() { $B/lbr6 --against "blueprint:$q/$2-$p.bps?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads 4 --tables /root/abstraction/k200 --out ef/$1-$2.json --deal-rows ef/$1-$2.csv 2> ef/$1-$2.err || tail -c 300 ef/$1-$2.err; cp ef/$1-$2.json $RES/ef-$1-$2.json; }
for x in A F; do attack fcpa6 $x 100000 1317380 --play "blueprint:/root/run/main/Z.bps?$R" > /dev/null; done; say "attackers"; python3 -I $PAIR ef/fcpa6-F.csv ef/fcpa6-A.csv "fcpa6 wins, F minus A" | tee $RES/ef-fcpa6-F.pair.json
for x in A F; do attack wide-t $x 6000 1317381 > /dev/null; done; python3 -I $PAIR ef/wide-t-F.csv ef/wide-t-A.csv "wide-T wins, F minus A" | tee $RES/ef-wide-t-F.pair.json
rm -f ef/E-$p.bps; say "EF DONE"
