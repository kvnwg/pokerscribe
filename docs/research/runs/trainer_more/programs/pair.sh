#!/bin/bash
# pair.sh : the same training with and without 4 boards more for all-ins, one thread each, and a match of each against the stranger S3-4.bps
# of ../../trainer_hands (small3.sh there). L is hands_lab and V is vec_lab of that folder, built with run_outs.patch in.
# c3-B.json is the three-player spec of small3.sh with "every_hand": true and, if B isn't 0, "run_outs": B.
L=${L:?} V=${V:?} H=${H:-/root/hands} K=${K:-/root/abstraction/k200-second}
tr() { # name, spec, rounds
  touch $1-1.go; TIMEFORMAT='%U %S'; { time ROUNDS_IN_ALL=$3 RAYON_NUM_THREADS=1 $L train $2 128 1319740 $3 100000 1 $1.bps > $1.jsonl 2> $1.err; } 2> $1.time; echo "$1: $3 rounds, user+system $(tail -1 $1.time)"; }
duel() { $V duel --spec $H/spec3.json --rows $H/rows1.bin --second $K --second-rows $H/rows2.bin --pairs "$1-1.bps:$H/S3-4.bps@2" --deals 200000 --from 0 --seed 1319740 --each match-$1 > $1.match 2>> $1.err; }
tr p0 c3-0.json 2000000 & tr p4 c3-4.json 1650000 & wait          # meant as equal time; the boards got 8% less of it
(tr e0 c3-0.json 1650000; tr l0 c3-0.json 6600000) & tr l4 c3-4.json 6600000 & wait     # equal rounds, early and late
for x in p0 p4 e0 l0 l4; do duel $x; done
R=$(dirname "$0")/../../trainer_hands/programs/read_versus.py; python3 -I $R . match-p4 match-e0 match-p0; python3 -I $R . match-l0 match-l4
