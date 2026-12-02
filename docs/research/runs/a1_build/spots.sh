#!/bin/bash
# spots.sh: the timing spots of runs/phase9/measure (search-like 200bb spots with random
# ranges), into $SPOTS. turn_s2p is turn_s2 with every combo under 0.1% of the largest
# weight left out, as the search prunes.
set -euo pipefail
. "$(dirname "$0")/common.sh"
M=$REPO/docs/research/runs/phase9/measure
mkdir -p "$SPOTS"; cd "$SPOTS"
for a in "1 23.6" "2 23.6" "4 8" "5 4" "6 1.5"; do set -- $a; python3 "$M/mkspot.py" $1 $2 turn_s$1.json; done
for a in "11 20" "12 8" "13 3"; do set -- $a; python3 "$M/mkriver.py" $1 $2 river_s$1.json; done
python3 - <<'PY'
import json
d = json.load(open("turn_s2.json"))
for who, r in d["ranges"].items():
    top = max(r.values())
    d["ranges"][who] = {c: w for c, w in r.items() if w >= 0.001 * top}
json.dump(d, open("turn_s2p.json", "w"))
PY
ls
