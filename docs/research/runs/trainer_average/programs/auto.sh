#!/bin/bash
# Waits for each point's files, plays the registered pairs, removes the files of the first two points and lets the training go on.
cd /root/run; M=main; RES=/home/user/pokerscribe/docs/research/runs/trainer_average/results/k200; mkdir -p "$RES"
s=1317373
for p in 4500000 9000000 18000000; do
  until [ -e $M/ready-$p ]; do sleep 2; pgrep -f "average_lab train spec.json" > /dev/null || { echo "training is gone"; exit 1; }; done
  f=$M/duel-$p.jsonl; q=/root/run/$M
  ./duel.sh $f $s 400000 0 "$q/B-$p.bps:$q/A-$p.bps,$q/C-$p.bps:$q/A-$p.bps,$q/D-$p.bps:$q/A-$p.bps,$q/L-$p.bps:$q/A-$p.bps,$q/C-$p.bps:$q/B-$p.bps"
  sed "s#$q/##g" $f > "$RES/duel-$p.jsonl"; cp $M/log "$RES/training.jsonl"
  echo "== $p"; python3 -I read_duel.py $f
  [ $p = 18000000 ] || { rm -f $M/?-$p.bps; touch $M/go-$p; }
  s=$((s + 1))
done
