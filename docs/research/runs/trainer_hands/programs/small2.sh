#!/bin/bash
# small2.sh : the four-player table. Trainings of one thread and 1,800 s each, four side by side, so that every setting meets the
# same machine. Batch 1: the stranger (second card tables), today's trainer, 128 and all hands. Batch 2: second trainings of those
# three, and 32 hands. Read at half and at the end. Rounds expected (discounts): speed-four.jsonl, one thread.
cd /root/hands; L=/root/hands-target/release/examples/hands_lab; T=1800
grep -q '"threads": 1' spec4.json || { echo "spec4.json must say one thread"; exit 1; }
sed 's#/root/abstraction/k200#/root/abstraction/k200-second#' spec4.json > spec4-second.json
run() { # NAME WAY SEED SPEC
  R=$(python3 -I -c "
import json
v=[r['per_second'] for r in map(json.loads,open('speed-four.jsonl')) if r['way']=='$2']
print(int(v[-1]*$T))")
  touch $1-1.go; $L train $4 $2 $3 $R $T 2 $1.bps > train-$1.jsonl 2> train-$1.err || { echo "TRAINING $1 FAILED"; tail -3 train-$1.err; }
}
batch() { while [ $# -gt 0 ]; do run $1 $2 $3 $4 & shift 4; done; wait; }
echo "$(date -u +%T) batch 1"
batch S4 one 1317419 spec4-second.json four-one one 1317420 spec4.json four-128 128 1317423 spec4.json four-all all 1317424 spec4.json
cat train-S4.jsonl train-four-{one,128,all}.jsonl | grep '"file"' | cut -c1-200
read_all() { for x in "$@"; do ./versus.sh $x-2 $x-2.bps 1317429 400000 spec4.json S4-2.bps; ./versus.sh $x-1 $x-1.bps 1317429 400000 spec4.json S4-2.bps; done; }
read_all four-all four-one four-128
python3 -I read_versus.py match four-all-1 four-one-1 four-128-1; python3 -I read_versus.py match four-all-2 four-one-2 four-128-2
echo "$(date -u +%T) batch 2"
batch four-32 32 1317422 spec4.json four-oneb one 1317425 spec4.json four-128b 128 1317426 spec4.json four-allb all 1317427 spec4.json
cat train-four-{32,oneb,128b,allb}.jsonl | grep '"file"' | cut -c1-200
read_all four-32 four-oneb four-128b four-allb
python3 -I read_versus.py match four-all-1 four-allb-1 four-one-1 four-oneb-1 four-32-1 four-128-1 four-128b-1
python3 -I read_versus.py match four-all-2 four-allb-2 four-one-2 four-oneb-2 four-32-2 four-128-2 four-128b-2
echo "$(date -u +%T) ALL DONE"
