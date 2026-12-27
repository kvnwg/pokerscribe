#!/bin/bash
# Question 1 of README.md, part 7: learners who start with nothing and play against five of our file with a patch. The recipe, the seeds and the judging
# deals are ../adapting's (curve.sh there), so its figures for the plain file stand beside these. $0, offline.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH='.../big-1319016.patch?from=1.6' PY=python-with-torch-and-the-binding ABR6=.../abr6 OUT=folder bash learn.sh
# NAME: what the runs are called (letters and digits). STEPS="short long before": 100,000 hands (8 trainings) and a million (4) with many sizes
# everywhere, and a million (2) with many sizes only before the flop. "two": "long" with 2 trainings instead of 4. READ: other reading rules of the file under the patch. PATCH=none: against the plain file. What is there isn't done again.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); C=$D/../adapting/curve.sh; OUT=${OUT:?}; NAME=${NAME:-big}; export PY ABR6
R=${READ:-never-all-in+near-all-in}; A="patched:blueprint:${OURS:?}?tables=${TABLES:?}&read=$R&map=1|${PATCH:?}"
[ "$PATCH" = none ] && A="blueprint:$OURS?read=$R" # The learner's program takes the plain file's card tables beside the name, not in it.
for step in ${STEPS:-short long before}; do
  case $step in
    short) HANDS=100000 GRIDS=wide bash "$C" "$OUT" train "$NAME" "$A" "$TABLES"; ONLY=wide-100000 bash "$C" "$OUT" eval "$NAME" "$A" "$TABLES";;
    long) HANDS=1000000 GRIDS=wide bash "$C" "$OUT" train "$NAME" "$A" "$TABLES"; ONLY=wide-1000000 bash "$C" "$OUT" eval "$NAME" "$A" "$TABLES";;
    two) HANDS=1000000 GRIDS=wide MANY=2 bash "$C" "$OUT" train "$NAME" "$A" "$TABLES"; ONLY=wide-1000000 bash "$C" "$OUT" eval "$NAME" "$A" "$TABLES";;
    before) HANDS=1000000 GRIDS=before MANY=2 bash "$C" "$OUT" train "$NAME" "$A" "$TABLES"; ONLY=before bash "$C" "$OUT" eval "$NAME" "$A" "$TABLES";;
    *) echo "no step $step"; exit 2;;
  esac
done
