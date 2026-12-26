#!/bin/bash
# One part of the trial of README.md on a machine of its own. $0, 4 cores, 15 GB, about 20 GB of disk. From the repository's root:
#   PART=1 bash docs/research/runs/exam/thinker/helper.sh          (PART=1, 2, 3 or 4; the same command goes on after a stop)
# It builds the engine, makes lab files of its own (another training of the same recipe, so nothing big has to be sent), plays its rows, and leaves the raw rows and
# the reading in docs/research/runs/exam/thinker/results/part-N/. Commit that folder. Nothing else runs beside it: it takes all four cores.
set -uo pipefail
PART=${PART:?1, 2, 3 or 4}; HERE=docs/research/runs/exam/thinker; W=${W:-$HOME/thinker-part-$PART}; mkdir -p "$W"
case $PART in
  1) ROWS="strangers-2 copies-2"; NO_S= ;;
  2) ROWS="formula-2 amateur-2 learned-2"; NO_S=1 ;;
  3) ROWS="lone wide-t"; NO_S= ;;
  4) ROWS="both-amateur both-formula both-learned"; NO_S=1 ;;
  *) echo "PART is 1, 2, 3 or 4"; exit 1 ;;
esac
(cd engine && cargo build --release -p abstraction -p blueprint -p search && cargo build --release -p exam --example forks) || exit 1
BIN=$PWD/engine/target/release
L=$W SB=$((1318985 + 3 * PART)) SL=$((1318986 + 3 * PART)) SS=$((1318987 + 3 * PART)) WITHOUT_S=$NO_S BIN=$BIN T=4 bash "$HERE/lab.sh" || exit 1
L=$W FORKS=$BIN/examples/forks T=4 bash "$HERE/trial.sh" $ROWS || exit 1
OUT=$HERE/results/part-$PART; mkdir -p "$OUT"
cp "$W"/trial/*.jsonl "$OUT/"; cat "$W/steps.txt" "$W/trial/steps.txt" > "$OUT/steps.txt"
for r in $ROWS; do echo "== $r"; case $r in both-*) N=council,both ;; *) N=search ;; esac; python3 "$HERE/read.py" $N "$W/trial/$r.jsonl"; done | tee "$OUT/reading.txt"
echo "PART $PART DONE: commit $OUT"
