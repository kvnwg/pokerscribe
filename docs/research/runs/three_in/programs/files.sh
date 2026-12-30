#!/bin/bash
# base: 60 card groups; stranger: 60 that sort the cards differently. 40 minutes each, 4 cores
cd ~/three; T=4
file() { ./bin/abstraction-build build --buckets 60 --seed $2 --threads $T --out $1 > $1.groups.txt 2>&1 || exit 1
 echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$PWD/$1\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > $1.json
 ./bin/hands_lab train $1.json 128 $3 30760000 2400 1 $1-new.bps > $1.jsonl 2> $1.err && mv $1-new-1.bps $1.bps; date -u; }
file base 1321141 1321142; file other 1321143 1321144
