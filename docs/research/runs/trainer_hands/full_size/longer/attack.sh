#!/bin/bash
# The lab's attacker: LBR6 fcpa6 against two copies of each file at three players, on the same deals (README.md, rule 5). $0. Then attack.py FOLDER.
#   bash docs/research/runs/trainer_hands/full_size/longer/attack.sh LBR6 FOLDER NAME:MILLIONS...     for example quarter-1:27
# LBR6: the program of engine/crates/lbr6. FOLDER: lab.sh's. Before the flop the attacker plays as the stranger does, so its own play is the same against every file. Waits for a file that isn't there yet.
set -euo pipefail
B=$(realpath "$1") W=$(realpath "$2"); shift 2
R="read=never-all-in+near-all-in" S=$W/stranger/file-4500000.bps; mkdir -p "$W/attack"
for x in "$@"; do
  name=${x%:*} m=${x#*:} o=$W/attack/${x%:*}-${x#*:}; file=$W/$name/file-$(python3 -c "print(round($m * 1000000))").bps
  [ -s "$o.csv" ] && continue
  until [ -s "$file" ]; do sleep 10; done; sleep 2
  "$B" --against "blueprint:$file?$R" --settings fcpa6 --play "blueprint:$S?$R" --players 3 --deals "${DEALS:-300000}" --seed "${SEED:-1317831}" --threads "${THREADS:-4}" --out "$o.json" --deal-rows "$o.part" > /dev/null
  mv "$o.part" "$o.csv"; echo "$(date -u +%T) $x attacked"
done
echo "$(date -u +%T) attack done"
