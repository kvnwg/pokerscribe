#!/bin/bash
# Is BR6 seat by seat the same question as BR6 in all six seats at once? $0 (PLAN.md, "Seat by seat"). On the lab's small finer file with the big training's unit and floor:
# one whole run, and six runs with --seat, a sixth of the rounds and a sixth of the hands each, the discounts at the same share of the rounds. The seeds are this training's dry runs'.
#   bash seats.sh DIR LAB       DIR: a new folder with 1 GB free. LAB: the long practice's folder. About 20 minutes a seed on 4 free cores.
set -uo pipefail
D=${1:?a folder outside the repo}; LAB=${2:-$HOME/long-practice-lab}; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"
[ -s "$D/deeper.bps" ] || python3 -c "
import importlib.util, sys
s = importlib.util.spec_from_file_location('d', '$H/dry_run.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.deeper(sys.argv[1], sys.argv[2])" "$LAB/files/flopturn-100.bps" "$D/deeper.bps" || exit 1
play() { # NAME, then what differs
  local n=$1; shift
  [ -s "$D/$n.json" ] || { "$LAB/now/release/blueprint" respond --strategy "$D/deeper.bps" --tables "$LAB/tables/flopturn" --out "$D/answer.bps" --threads 4 "$@" > "$D/$n.part" && mv "$D/$n.part" "$D/$n.json"; } || { echo "FAILED at $n"; exit 1; }
  echo "$(date -u +%FT%TZ) $n done"
}
for SEED in ${SEEDS:-1320108 1320109}; do
  play "whole-$SEED" --iterations 128052000 --linear 4268400,64026000 --seed "$SEED" --value-hands 24000000 --value-seed "$SEED"
  for K in 0 1 2 3 4 5; do play "seat-$K-$SEED" --seat "$K" --iterations 21342000 --linear 711400,10671000 --seed "$SEED" --value-hands 4000000 --value-seed "$SEED"; done
done
rm -f "$D/answer.bps"; echo "ALL DONE"
