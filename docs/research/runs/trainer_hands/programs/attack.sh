#!/bin/bash
# attack.sh SEED FILE... : LBR6-fcpa6, 100,000 deals, from each six-player file on the same deals; the stranger plays its answers.
cd /root/hands; mkdir -p attack; SEED=$1; shift; R="read=never-all-in+near-all-in"
for x in "$@"; do
  /root/hands-target/release/lbr6 --against "blueprint:$x.bps?$R" --settings fcpa6 --play "blueprint:P.bps?$R" --deals 100000 --seed $SEED --players 6 --threads 4 --tables /root/abstraction/k200 --out attack/$x.json --deal-rows attack/$x.csv 2> attack/$x.err || { echo "ATTACK $x FAILED"; tail -c 300 attack/$x.err; }
done
P=/home/user/pokerscribe/docs/research/runs/audit_2026_12_23/programs/x22/paired.py
for x in "${@:2}"; do python3 -I $P attack/$x.csv attack/$1.csv "fcpa6 wins, $x minus $1"; done
