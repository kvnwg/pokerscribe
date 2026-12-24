#!/bin/bash
# tree.sh : the bigger tree (six-mwi) with 128 hands a deal, 40 minutes on 4 threads, as six-128-2 had. Then both, and today's trainer's
# file: one seat among five strangers, the ten weaker tables, bets off the menu, fcpa6. Same cards for all.
cd /root/hands; B=/root/hands-target/release; L=$B/examples/hands_lab; K=/root/abstraction/k200; R="read=never-all-in+near-all-in"; mkdir -p tree
sed 's/"menu": "six-lean"/"menu": "six-mwi", "limp": "merged"/' spec6.json > spec6-mwi.json
if [ ! -s mwi-128.bps ]; then
  [ -s speed-mwi.jsonl ] || { echo "$(date -u +%T) six-mwi, speed"; $L speed spec6-mwi.json 128 1317402 60 3 > speed-mwi.jsonl 2> mwi.err || { echo "TREE SPEED FAILED"; tail -3 mwi.err; exit 1; }; }
  cat speed-mwi.jsonl; n=$(tail -1 speed-mwi.jsonl | python3 -I -c "import json,sys; print(int(json.loads(sys.stdin.read())['per_second']*2400))")
  echo "$(date -u +%T) six-mwi, 128 hands, 24.9M rounds (40 minutes with enough memory; this one swaps), discounts for $n"
  ROUNDS_IN_ALL=24890000 $L train spec6-mwi.json 128 1317408 $n 14400 1 mwi-128.bps > train-mwi-128.jsonl 2> mwi.err || { echo "TREE TRAINING FAILED"; tail -3 mwi.err; exit 1; }
  mv mwi-128-1.bps mwi-128.bps; grep '"file"' train-mwi-128.jsonl
fi
step() { local f=tree/$1; shift; [ -s "$f" ] && return; "$@" > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || echo "$f FAILED: $(tail -c 300 "$f.err")"; }
F=lean=six-128-2.bps,mwi=mwi-128.bps,today=six-one-2.bps
seat() { step "$1.json" $B/examples/free_check --files $F --tables $K --at "$2" --seed $3 --sessions $4 --threads 4; echo "$(date -u +%T) $1 played"; }
for x in six-128-2 mwi-128; do for l in 0,1,1,1,1,1 1,0,0,0,0,0; do
  step "among-$x-${l%%,*}.json" $B/blueprint table-match --strategies "$x.bps?$R,S.bps?$R" --lineup $l --deals 4000000 --seed 1317413 --threads 4 --aivat off --map on
done; done; echo "$(date -u +%T) strangers played"
i=0; for t in mixed stations nits tags lags maniacs fish247; do seat $t $t $(echo 1317414 1317415 1317416 1317421 1317431 1317434 1317435 | cut -d" " -f$((i+1))) 10000; i=$((i+1)); done
seat formula formula 1316668 10000; seat amateur amateur 1316669 10000; seat learned learned 1316670 10000
seat odd odd:six-128-2.bps 1317439 10000; seat minraise bots:minraise 1317440 5000; seat raise bots:raise 1317440 5000
for x in mwi-128 six-128-2; do step "fcpa6-$x.txt" $B/lbr6 --against "blueprint:$x.bps?$R" --settings fcpa6 --play "blueprint:S.bps?$R" --deals 100000 --seed 1317417 --players 6 --threads 4 --out tree/fcpa6-$x.json --deal-rows tree/fcpa6-$x.csv --line-rows tree/fcpa6-$x.lines.csv; done
python3 -I /home/user/pokerscribe/docs/research/runs/audit_2026_12_23/programs/x22/paired.py tree/fcpa6-mwi-128.csv tree/fcpa6-six-128-2.csv "fcpa6 wins, the bigger tree minus today's"
python3 -I lines.py tree/fcpa6-mwi-128.lines.csv tree/fcpa6-six-128-2.lines.csv; gzip -f tree/*.lines.csv
echo "$(date -u +%T) TREE DONE"
