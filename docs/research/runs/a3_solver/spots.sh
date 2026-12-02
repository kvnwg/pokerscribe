#!/bin/bash
# spots.sh DIR: the search's timing spots of runs/phase9/measure (search-like 200bb turn and
# river spots with random ranges), as A1 used them (runs/a1_build/spots.sh). turn_s2p is
# turn_s2 with every combo under 0.1% of the largest weight left out, as the search prunes.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
M=$(cd "$HERE/../phase9/measure" && pwd)
mkdir -p "$1"; cd "$1"
for a in "1 23.6" "2 23.6" "4 8" "5 4"; do set -- $a; python3 "$M/mkspot.py" $1 $2 turn_s$1.json; done
for a in "11 20" "12 8" "13 3"; do set -- $a; python3 "$M/mkriver.py" $1 $2 river_s$1.json; done
python3 - <<'PY'
import json
d = json.load(open("turn_s2.json"))
for who, r in d["ranges"].items():
    top = max(r.values())
    d["ranges"][who] = {c: w for c, w in r.items() if w >= 0.001 * top}
json.dump(d, open("turn_s2p.json", "w"))
PY
