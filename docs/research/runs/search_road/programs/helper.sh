#!/bin/bash
# One part of the lab test of ../PLAN.md on a machine of its own. $0, 4 cores, 15 GB of memory, about 25 GB of disk. From the repository's root:
#   PART=1 bash docs/research/runs/search_road/programs/helper.sh        (the parts: see PLAN.md; the same command goes on after a stop)
# It builds the engine, trains lab files of its own (the same recipe, other seeds, so the parts are independent trainings), fetches the outside bot's small file if a row needs it
# (28.3 GB twice, 48 minutes, 11 GB of memory), plays its rows and packs them UNREAD into docs/research/runs/search_road/rows/part-N/. Commit that folder. Nothing else runs beside it.
set -uo pipefail
PART=${PART:?a part of PLAN.md}; HERE=$PWD/docs/research/runs/search_road; L=${L:-$HOME/search-road-$PART}; mkdir -p "$L"
source "$HERE/programs/parts.sh" || exit 1      # LIVE, LIVE_TURN, PIECES, NEEDS and SEEDS of this part
echo 1 > /proc/sys/vm/overcommit_memory         # the trainer asks for 17 GB at once and touches less
cp -n docs/research/runs/trainer_hands/programs/hands_lab.rs engine/crates/blueprint/examples/ 2> /dev/null
(cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p blueprint --example hands_lab && cargo build --release -p exam --example forks) || exit 1
export BIN=$PWD/engine/target/release L
for f in $NEEDS; do case $f in
  B) [ -s "$L/B/B-small.plcp" ] || bash docs/research/runs/outside_bot/small/get.sh "$L/B" 4 || exit 1;;
  *) SEEDS=$SEEDS bash "$HERE/programs/files.sh" "$f" || exit 1;;
esac; done
file() { echo "blueprint:$L/$1.bps?tables=$L/$1&read=never-all-in+near-all-in&map=1"; }
A=$(file base) O=$(file other) B="plcp:$L/B/B-small.plcp?tables=$L/B/buckets-200" OUT=$L/rows FORKS=$BIN/examples/forks LIVE=$LIVE LIVE_TURN=$LIVE_TURN bash "$HERE/programs/match.sh" $PIECES || exit 1
to=$HERE/rows/part-$PART; mkdir -p "$to"; tar czf "$to/rows.tar.gz" -C "$L/rows" . && cp "$L/steps.txt" "$to/files.txt"
echo "PART $PART DONE, unread: commit $to"
