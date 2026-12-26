#!/bin/bash
# What comes after the training, tried on the dry run's own small files ($0, about 20 minutes on 4 cores): the small form, the exam's tables with the file
# alone, small, and with the council on top, and BR6. No figure here says anything: the files had a few minutes of training.
#   bash after.sh ROOT TABLES      ROOT: rehearse.py's --root after it has passed; TABLES: its card tables
set -uo pipefail
R=${1:?}; K=${2:?}; E="$R/engine-bin"; A="$R/after"; mkdir -p "$A"; READ="read=never-all-in+near-all-in"
NEW=$(ls "$R"/bucket/runs/one-tree-dry/artifacts/one-tree-*.bps | sort -V | tail -1); BIG="$R/bucket/runs/hands-file-2/artifacts/hands-file-1438500000.bps"
OPTIONS=$(python3 -c "import json; print(json.load(open('$(cd "$(dirname "$0")/../../../../../.." && pwd)/docs/research/runs/exam/outside/council-pays-first.json'))['options'])")
step() { local n=$1; shift; "$@" > "$A/$n.out" 2> "$A/$n.err" && echo "$(date -u +%T) $n: done" || { echo "$(date -u +%T) $n: FAILED: $(tail -c 300 "$A/$n.err")"; exit 1; }; }
SMALL="$A/small.bps"; rm -f "$SMALL" "$A/undone.bps"
step small-make "$E" small make "$NEW" "$SMALL"
step small-check "$E" small check "$NEW" "$SMALL"
step small-undo "$E" small undo "$SMALL" "$A/undone.bps"
cmp "$NEW" "$A/undone.bps" && rm "$A/undone.bps" && echo "the small form gives the same file back: $(stat -c %s "$NEW") bytes, small $(stat -c %s "$SMALL")" || exit 1
# The same deals with the whole file and with the small one, against big-tree's stand-in: every hand must be the same (the first line of the rows names the file).
for x in whole:"$NEW" small:"$SMALL"; do
  step "match-${x%%:*}" "$E" table-match --strategies "${x#*:}?$READ,$BIG?$READ" --map on --deals 2000 --seed 1319729 --tables "$K" --threads 4 --rows "$A/match-${x%%:*}.rows"
done
cmp <(tail -n +2 "$A/match-whole.rows") <(tail -n +2 "$A/match-small.rows") && echo "the same hands with both forms" || exit 1
# The exam's tables: the file, its small form, and today's safer council on top of either. Weak players of tuning seed 1,316,699 (trying things out).
F="tables=$K&$READ&map=1"
for t in formula amateur "strong:blueprint:$BIG?$F"; do n=$(echo "${t%%:*}")
  step "exam-$n" "$E" exam play --seed 1316699 --table "$t" --arms "blueprint:$NEW?$F,blueprint:$SMALL?$F,council:$NEW?$F&$OPTIONS,council:$SMALL?$F&$OPTIONS" --sessions "${SESSIONS:-24}" --threads 4
done
# BR6 learns every line by itself, also against a file whose lines share their copies.
step br6 "$E" respond --strategy "$NEW" --tables "$K" --out "$A/answer.bps" --iterations "${ROUNDS:-400000}" --linear 4000,160000 --threads 4 --seed 1319729 --value-hands 200000 --value-seed 1319729
rm -f "$A/answer.bps"; echo "AFTER: PASSED"
