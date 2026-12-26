#!/bin/bash
# One part of the trial of README.md on a machine of its own. $0, 4 cores, 15 GB, about 20 GB of disk. From the repository's root:
#   PART=1 bash docs/research/runs/exam/thinker/helper.sh          (PART=1 to 6; the same command goes on after a stop)
# It builds the engine, makes lab files of its own (another training of the same recipe, so nothing big has to be sent), plays its rows, and leaves the raw rows and
# the reading in docs/research/runs/exam/thinker/results/part-N/. Commit that folder. Nothing else runs beside it: it takes all four cores.
set -uo pipefail
PART=${PART:?1 to 6}; HERE=docs/research/runs/exam/thinker; W=${W:-$HOME/thinker-part-$PART}; mkdir -p "$W"
SEEDS=$((1318985 + 3 * PART)); NO_B=
case $PART in
  1) ROWS="strangers-2 copies-2"; NO_S= ;;
  2) ROWS="formula-2 amateur-2 learned-2"; NO_S=1 ;;
  3) ROWS="lone wide-t"; NO_S= ;;
  4) ROWS="both-amateur both-formula both-learned"; NO_S=1 ;;
  5) ROWS="sharp-strong sharp-weak"; NO_S=; SEEDS=1319445 ;;
  6) ROWS="bad-chips bad-forks big-formula big-amateur big-learned"; NO_S=; NO_B=1; SEEDS=1319448 ;;   # needs big-tree's file; bad-chips-2 and bad-forks-2 only if bad-chips isn't bad
  *) echo "PART is 1 to 6"; exit 1 ;;
esac
(cd engine && cargo build --release -p abstraction -p blueprint -p search && cargo build --release -p exam --example forks) || exit 1
BIN=$PWD/engine/target/release
if [ -n "$NO_B" ]; then
  export BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps} BIG_CARDS=${BIG_CARDS:-$W/k200}
  [ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE isn't big-tree's small file: the manager knows how to get it"; exit 1; }
  [ -s "$BIG_CARDS/flop.abs" ] || "$BIN/abstraction-build" build --out "$BIG_CARDS" --buckets 200 --threads 4 || exit 1
fi
L=$W SB=$SEEDS SL=$((SEEDS + 1)) SS=$((SEEDS + 2)) WITHOUT_S=$NO_S WITHOUT_B=$NO_B BIN=$BIN T=4 bash "$HERE/lab.sh" || exit 1
L=$W FORKS=$BIN/examples/forks T=4 bash "$HERE/trial.sh" $ROWS || exit 1
OUT=$HERE/results/part-$PART; mkdir -p "$OUT"
cp "$W"/trial/*.jsonl "$OUT/"; cat "$W/steps.txt" "$W/trial/steps.txt" > "$OUT/steps.txt"
for r in $ROWS; do echo "== $r"; case $r in both-*) N=council,both ;; sharp-* | bad-* | big-*) N=thinker ;; *) N=search ;; esac; python3 "$HERE/read.py" $N "$W/trial/$r.jsonl"; done | tee "$OUT/reading.txt"
echo "PART $PART DONE: commit $OUT"
