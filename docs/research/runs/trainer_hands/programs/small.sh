#!/bin/bash
# small.sh : the four-player table. A stranger of its own on the second card tables, speeds, then the five trainings, 600 s each.
cd /root/hands; L=/root/hands-target/release/examples/hands_lab
sed 's#/root/abstraction/k200#/root/abstraction/k200-second#' spec4.json > spec4-second.json
echo "$(date -u +%T) speeds, four players"
$L speed spec4.json one,8,32,128,all 1317402 30 2 > speed-four.jsonl 2> speed4.err || { echo "SPEED FAILED"; tail -3 speed4.err; exit 1; }
cut -c1-140 speed-four.jsonl
R=$(python3 -I -c "
import json
print([r['per_second'] for r in map(json.loads,open('speed-four.jsonl')) if r['way']=='one'][-1]*600//1)" | cut -d. -f1)
$L train spec4-second.json one 1317419 $R 600 1 S4.bps > train-S4.jsonl 2> train-S4.err || { echo "STRANGER FAILED"; tail -3 train-S4.err; exit 1; }
mv S4-1.bps S4.bps; grep '"file"' train-S4.jsonl | cut -c1-260
./queue.sh four spec4.json S4.bps 600 1317429 400000 one:1317420 all:1317424 32:1317422 8:1317421 128:1317423
