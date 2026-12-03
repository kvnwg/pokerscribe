#!/bin/sh
# Safeguard 2's off-tree shares at the seven training tables (the screen's job reports them in
# the arena only): G4's diagnosis (runs/phase8/g4_diagnosis/diag.py, B0 the base) with the lab
# file as built and with never-all-in+last-node in the app's seat, on the free check's decks
# (table i on 1,301,201 + i, as screen-free.json's tables). Needs the Python bindings with
# Strategy.reading (reading_binding_after_s1a.patch, built into READING_PY).
#
#   sh offtree.sh FILE HANDS JOBS OUT READING_PY
set -eu
FILE=$1 HANDS=$2 JOBS=$3 OUT=$4 READING_PY=$5
D=docs/research/runs/phase8/g4_diagnosis
i=0
for t in mixed stations nits tags lags maniacs fish247; do
  seed=$((1301201 + i))
  for arm in built NL; do
    case $arm in
      built) agent="blueprint:$FILE?map=1" ;;
      NL) agent="blueprint:$FILE?read=never-all-in+last-node&map=1" ;;
    esac
    PYTHONPATH="$READING_PY:." python3 "$D/diag.py" "$agent" "$t" "$seed" "$HANDS" "$JOBS" \
      "$OUT/$arm-$t"
  done
  i=$((i + 1))
done
for arm in built NL; do
  python3 "$D/analyze.py" "$OUT/$arm"-* > "$OUT/analyze-$arm.txt"
done
