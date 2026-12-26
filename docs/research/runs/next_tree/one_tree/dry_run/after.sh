#!/bin/bash
# What comes after the training, tried on the dry run's own small files ($0, about 20 minutes on 4 cores): the small form, the exam's tables with the file
# alone, small, and with the council on top, and BR6. No figure here says anything: the files had a few minutes of training.
#   bash after.sh ROOT TABLES [OWN]     ROOT: rehearse.py's --root after it has passed; TABLES: its card tables; OWN: the new file's own (its --own)
# With OWN each file plays with its own tables, as in a launch with finer cards. BR6 then answers a file of a much smaller tree with those tables, trained here in
# a minute: with a copy for every line the big one would need 37 GB.
set -uo pipefail
R=${1:?}; K=${2:?}; OWN=${3:-}; E="$R/engine-bin"; A="$R/after"; mkdir -p "$A"; READ="read=never-all-in+near-all-in"
NEW=$(ls "$R"/bucket/runs/one-tree-dry/artifacts/one-tree-*.bps | sort -V | tail -1); BIG="$R/bucket/runs/hands-file-2/artifacts/hands-file-1438500000.bps"
OPTIONS=$(python3 -c "import json; print(json.load(open('$(cd "$(dirname "$0")/../../../../../.." && pwd)/docs/research/runs/exam/outside/council-pays-first.json'))['options'])")
step() { local n=$1; shift; "$@" > "$A/$n.out" 2> "$A/$n.err" && echo "$(date -u +%T) $n: done" || { echo "$(date -u +%T) $n: FAILED: $(tail -c 300 "$A/$n.err")"; exit 1; }; }
CARDS=(--tables "$K"); [ -z "$OWN" ] || CARDS=(--aivat off)       # without --tables a match takes the ones that each file's header names
SMALL="$A/small.bps"; rm -f "$SMALL" "$A/undone.bps"
step small-make "$E" small make "$NEW" "$SMALL"
step small-check "$E" small check "$NEW" "$SMALL"
step small-undo "$E" small undo "$SMALL" "$A/undone.bps"
cmp "$NEW" "$A/undone.bps" && rm "$A/undone.bps" && echo "the small form gives the same file back: $(stat -c %s "$NEW") bytes, small $(stat -c %s "$SMALL")" || exit 1
# The same deals with the whole file and with the small one, against big-tree's stand-in: every hand must be the same (the first line of the rows names the file).
for x in whole:"$NEW" small:"$SMALL"; do
  step "match-${x%%:*}" "$E" table-match --strategies "${x#*:}?$READ,$BIG?$READ" --map on --deals 2000 --seed 1319729 "${CARDS[@]}" --threads 4 --rows "$A/match-${x%%:*}.rows"
done
cmp <(tail -n +2 "$A/match-whole.rows") <(tail -n +2 "$A/match-small.rows") && echo "the same hands with both forms" || exit 1
# The exam's tables: the file, its small form, and today's safer council on top of either. Weak players of tuning seed 1,316,699 (trying things out).
F="tables=$K&$READ&map=1"; N="tables=${OWN:-$K}&$READ&map=1"
for t in formula amateur "strong:blueprint:$BIG?$F"; do n=$(echo "${t%%:*}")
  step "exam-$n" "$E" exam play --seed 1316699 --table "$t" --arms "blueprint:$NEW?$N,blueprint:$SMALL?$N,council:$NEW?$N&$OPTIONS,council:$SMALL?$N&$OPTIONS" --sessions "${SESSIONS:-4}" --threads 4
done
# BR6 learns every line by itself, also against a file whose lines share their copies.
if [ -n "$OWN" ]; then
  rm -rf "${A:?}/little"; mkdir -p "$A/little"
  python3 - "$OWN" "$A/little.json" << 'PY' || exit 1
import json, sys
menu = "spec:pre_hu=2.5x,a/3x,a/2.25x,a/a pre_mw=2.5x,a/a open_sb=3x,a flop_hu=0.33,0.75,a/0.75,a/a turn_hu=0.5,1,a/a river_hu=0.5,1,a/a flop_mw=0.5/- turn_mw=0.66/- river_mw=0.66/- limp=merged"
spec = {"players": 6, "stack_bb": 100, "menu": menu, "share": "spr13", "abstraction": sys.argv[1], "training": {"seed": 1319729, "threads": 4, "compact_scale": 100.0,
        "regret_floor": -3100000.0, "linear": [2000, 80000], "dense": {}, "every_hand": True, "hands_per_deal": 128}}
json.dump({"spec": spec, "until": 200000, "strategies": {"first": 200000, "factor": 2}, "stage_prefix": "little", "every_minutes": 30.0, "report_minutes": 1.0, "huge_pages": False,
           "streamed_export": True}, open(sys.argv[2], "w"))
PY
  step little "$E" --config "$A/little.json" --checkpoint-dir "$A/little"; NEW="$A/little/little-200000.bps"
fi
step br6 "$E" respond --strategy "$NEW" --tables "${OWN:-$K}" --out "$A/answer.bps" --iterations "${ROUNDS:-400000}" --linear 4000,160000 --threads 4 --seed 1319729 --value-hands 200000 --value-seed 1319729
rm -rf "${A:?}/answer.bps" "${A:?}/little"; echo "AFTER: PASSED"
