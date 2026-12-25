#!/bin/bash
# The lab's attacker: LBR6 fcpa6 against two copies of each longest file at three players, on the same deals (README.md). $0. Then read.py FOLDER.
#   bash docs/research/runs/trainer_hands/tremble_full/grows/attack.sh LBR6 FOLDER
# LBR6: the program of engine/crates/lbr6. FOLDER: lab.sh's. Before the flop the attacker plays as the stranger does, so its own play is the same against every file.
set -euo pipefail
B=$(realpath "$1") W=$(realpath "$2") R="read=never-all-in+near-all-in"; mkdir -p "$W/attack"
for x in e0-1 e0.005-1 e0-2 e0.005-2; do
  o=$W/attack/$x; [ -s "$o.csv" ] && continue
  "$B" --against "blueprint:$W/$x-6250000/strategy.bps?$R" --settings fcpa6 --play "blueprint:$W/stranger/strategy.bps?$R" --players 3 --deals "${DEALS:-300000}" --seed 1318350 --threads 4 \
    --out "$o.json" --deal-rows "$o.part" > /dev/null
  mv "$o.part" "$o.csv"; echo "$(date -u +%T) $x attacked"
done
