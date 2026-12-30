#!/bin/bash
# What the big training's unit and floor do to BR6, $0 (PLAN.md, "The unit and the floor"). The lab's own attack (LONG.md, "The second look", set 2: rounds, seeds, hands, one seat
# at a time) on the same file, with only those two numbers changed in its header. The lab's rows for the file as it is lie in ../../../shared_tree/lines/holes10-2/.
#   bash unit.sh DIR LAB       DIR: a new folder with 1 GB free. LAB: the long practice's folder. About 9 minutes a seat on 4 free cores.
set -uo pipefail
D=${1:?a folder outside the repo}; LAB=${2:-$HOME/long-practice-lab}; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"
[ -s "$D/deeper.bps" ] || python3 -c "
import importlib.util, sys
s = importlib.util.spec_from_file_location('d', '$H/dry_run.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.deeper(sys.argv[1], sys.argv[2])" "$LAB/files/flopturn-100.bps" "$D/deeper.bps" || exit 1
for K in ${SEATS:-5 3 0}; do
  [ -s "$D/deeper-$K.json" ] || { "$LAB/now/release/blueprint" respond --strategy "$D/deeper.bps" --tables "$LAB/tables/flopturn" --out "$D/answer.bps" --seat "$K" --iterations 213420752 --linear 7114025,106710376 \
    --threads 4 --seed 1320127 --value-hands 4000000 --value-seed 1320127 > "$D/deeper-$K.part" && mv "$D/deeper-$K.part" "$D/deeper-$K.json" || { echo "FAILED at seat $K"; exit 1; }; }
  echo "$(date -u +%FT%TZ) seat $K done"
done
rm -f "$D/answer.bps"; echo "ALL DONE"
