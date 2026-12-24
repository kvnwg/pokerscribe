#!/bin/bash
# small3.sh : the three-player table, a training long enough to stand where R+ and beyond stand. The stranger, today's trainer, 128
# and all hands side by side, one thread and 5,400 s each, a file every quarter. A short start of the same four together gives the speeds.
cd /root/hands; L=/root/hands-target/release/examples/hands_lab; T=5400
speed() { $L speed $2 $1 1317402 60 3 > speed-three-$3.part 2>> speed3.err; }
echo "$(date -u +%T) three players, speeds"
speed one spec3-second.json s & speed one spec3.json one & speed 128 spec3.json 128 & speed all spec3.json all & wait
cat speed-three-{one,128,all}.part > speed-three.jsonl; cut -c1-120 speed-three.jsonl
run() { # NAME WAY SEED SPEC
  R=$(python3 -I -c "
import json
v=[r['per_second'] for r in map(json.loads,open('speed-three.jsonl')) if r['way']=='$2']
print(int(v[-1]*$T))")
  echo "$1: about $R rounds"; touch $1-{1,2,3}.go; $L train $4 $2 $3 $R $T 4 $1.bps > train-$1.jsonl 2> train-$1.err || { echo "TRAINING $1 FAILED"; tail -3 train-$1.err; }
}
echo "$(date -u +%T) trainings"
run S3 one 1317428 spec3-second.json & run three-one one 1317436 spec3.json & run three-128 128 1317437 spec3.json & run three-all all 1317438 spec3.json & wait
cat train-S3.jsonl train-three-{one,128,all}.jsonl | grep '"file"' | cut -c1-200
for part in 1 2 3 4; do
  for x in three-all three-one three-128; do ./versus.sh $x-$part $x-$part.bps 1317430 400000 spec3.json S3-4.bps; done
  python3 -I read_versus.py match three-all-$part three-one-$part three-128-$part
done
echo "$(date -u +%T) THREE DONE"
