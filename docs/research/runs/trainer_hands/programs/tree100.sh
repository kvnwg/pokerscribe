#!/bin/bash
# tree100.sh : the bigger tree (six-mwi) against today's (six-lean), both with 100 card groups and 128 hands a deal, 40 minutes on 4 threads each.
# Then both: one seat among five strangers, the ten weaker tables, bets off the menu, fcpa6. Same cards for both.
cd /root/hands; B=/root/hands-target/release; L=$B/examples/hands_lab; K=/root/abstraction/k100; R="read=never-all-in+near-all-in"; T=tree100; mkdir -p $T
say() { echo "$(date -u +%T) $*"; }
sed 's#/abstraction/k200"#/abstraction/k100"#' spec6.json > spec100-lean.json
sed 's/"menu": "six-lean"/"menu": "six-mwi", "limp": "merged"/' spec100-lean.json > spec100-mwi.json
grep -q k100 spec100-lean.json && grep -q six-mwi spec100-mwi.json || { say "TREE FAILED: specs"; exit 1; }
for x in mwi lean; do
  [ -s speed100-$x.jsonl ] || { say "$x, speed"; $L speed spec100-$x.json 128 1317402 60 3 > speed100-$x.jsonl 2> $x.err || { say "TREE FAILED: speed $x"; tail -3 $x.err; exit 1; }; cat speed100-$x.jsonl; }
done
tail -1 speed100-mwi.jsonl | python3 -I -c "import json,sys; g=json.loads(sys.stdin.read())['gb']; sys.exit(g > 7.6)" || { say "TREE FAILED: too much memory for 100 groups"; exit 1; }
for x in mwi lean; do
  [ -s ${x}100-2.bps ] && continue
  n=$(tail -1 speed100-$x.jsonl | python3 -I -c "import json,sys; print(int(json.loads(sys.stdin.read())['per_second']*2400))")
  say "$x, 100 groups, 128 hands, about $n rounds"; touch ${x}100-1.go
  $L train spec100-$x.json 128 1317408 $n 2400 2 ${x}100.bps > train-${x}100.jsonl 2> $x.err || { say "TREE FAILED: training $x"; tail -3 $x.err; exit 1; }
  grep '"file"' train-${x}100.jsonl | cut -c1-200
done
step() { local f=$T/$1; shift; [ -s "$f" ] && return; "$@" > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || echo "$f FAILED: $(tail -c 300 "$f.err")"; }
F=lean=lean100-2.bps,mwi=mwi100-2.bps
seat() { step "$1.json" $B/examples/free_check --files $F --tables $K --at "$2" --seed $3 --sessions $4 --threads 4; say "$1 played"; }
among() { for l in 0,1,1,1,1,1 1,0,0,0,0,0; do
  step "among-$1-${l%%,*}.json" $B/blueprint table-match --strategies "$1.bps?$R,S.bps?$R" --lineup $l --deals 4000000 --seed 1317413 --threads 4 --aivat off --map on; done; }
among lean100-2; among mwi100-2; say "strangers played"
i=0; for t in mixed stations nits tags lags maniacs fish247; do seat $t $t $(echo 1317414 1317415 1317416 1317421 1317431 1317434 1317435 | cut -d" " -f$((i+1))) 10000; i=$((i+1)); done
seat formula formula 1316668 10000; seat amateur amateur 1316669 10000; seat learned learned 1316670 10000
seat odd odd:lean100-2.bps 1317439 10000; seat minraise bots:minraise 1317440 5000; seat raise bots:raise 1317440 5000
for x in mwi100-2 lean100-2; do step "fcpa6-$x.txt" $B/lbr6 --against "blueprint:$x.bps?$R" --settings fcpa6 --play "blueprint:S.bps?$R" --deals 100000 --seed 1317417 --players 6 --threads 4 --out $T/fcpa6-$x.json --deal-rows $T/fcpa6-$x.csv --line-rows $T/fcpa6-$x.lines.csv; done
python3 -I lines.py $T/fcpa6-mwi100-2.lines.csv $T/fcpa6-lean100-2.lines.csv > $T/lines.txt; gzip -f $T/*.lines.csv
among lean100-1; among mwi100-1; say "strangers played, files at half time"
python3 -I read_tree.py $T > $T/reading.txt 2>&1; cat $T/lines.txt $T/reading.txt
say "TREE100 DONE"
