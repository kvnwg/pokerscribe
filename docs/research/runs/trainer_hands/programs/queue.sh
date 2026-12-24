#!/bin/bash
# queue.sh TAG SPEC STRANGER SECONDS SEED DEALS WAY:TRAININGSEED... : one training after the other for SECONDS of training
# time each, read against the stranger halfway and at the end. Rounds expected (for the discounts) come from speed-TAG.jsonl.
cd /root/hands; TAG=$1 SPEC=$2 S=$3 T=$4 SEED=$5 N=$6; shift 6; L=/root/hands-target/release/examples/hands_lab
for x in "$@"; do
  way=${x%%:*} seed=${x##*:}; name=$TAG-$way${SUFFIX:-}
  R=$(python3 -I -c "
import json,sys
v=[r['per_second'] for r in map(json.loads,open('speed-$TAG.jsonl')) if r['way']=='$way']
print(int(v[-1]*$T))"); [ -n "$R" ] || { echo "NO SPEED FOR $way"; exit 1; }
  echo "$(date -u +%T) $name: seed $seed, $T s, about $R rounds"
  rm -f $name-*.ready $name-*.go; $L train $SPEC $way $seed $R $T 2 $name.bps > train-$name.jsonl 2> train-$name.err & pid=$!
  until [ -e $name-1.ready ]; do sleep 2; kill -0 $pid 2>/dev/null || { echo "TRAINING $name DIED"; tail -3 train-$name.err; exit 1; }; done
  ./versus.sh $name-1 $name-1.bps $SEED $N $SPEC $S; rm -f $name-1.bps; touch $name-1.go
  wait $pid || { echo "TRAINING $name FAILED"; tail -3 train-$name.err; exit 1; }
  ./versus.sh $name-2 $name-2.bps $SEED $N $SPEC $S
  grep '"file"' train-$name.jsonl | cut -c1-260; python3 -I read_versus.py match $name-1 $name-2
done
echo "$(date -u +%T) QUEUE $TAG DONE"
