#!/bin/bash
# One part of the lab test of ../PLAN.md on a machine of its own. $0, 4 cores, 15 GB of memory, about 15 GB of disk. From the repository's root:
#   PART=strangers bash docs/research/runs/search_road/programs/helper.sh        (the same command goes on after a stop)
#   outside     big-tree among five of the outside bot       needs the outside bot's small file (it makes it: 28.3 GB fetched twice, 50 minutes, 11 GB of memory)
#   strangers   big-tree among five of our own stranger      trains the stranger first (40 minutes)
#   weak        big-tree at the three weak tables            needs nothing more
#   explain     copies, the coarse file, the blind shares    needs the outside bot's small file and the coarse file
# First the bot's file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=): the manager knows how. It never goes into a repository.
# It builds the engine and the 200 card groups (10 minutes), plays its rows and packs them UNREAD into docs/research/runs/search_road/rows/PART/. Commit that folder. Nothing else runs beside it.
set -uo pipefail
PART=${PART:?outside, strangers, weak or explain}; HERE=$PWD/docs/research/runs/search_road; L=${L:-$HOME/search-road}; mkdir -p "$L"
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; [ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE is another file"; exit 1; }
source "$HERE/programs/parts.sh" || exit 1      # LIVE, LIVE_TURN, STOP, and the PIECES and NEEDS of this part
echo 1 > /proc/sys/vm/overcommit_memory         # the trainer asks for 17 GB at once and touches less
cp -n docs/research/runs/trainer_hands/programs/hands_lab.rs engine/crates/blueprint/examples/ 2> /dev/null
(cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p blueprint --example hands_lab && cargo build --release -p exam --example forks) || exit 1
export BIN=$PWD/engine/target/release L LIVE LIVE_TURN STOP HANDS PAIRS
[ -s "$L/k200/flop.abs" ] || "$BIN/abstraction-build" build --out "$L/k200" --buckets 200 --threads 4 || exit 1
for f in $NEEDS; do case $f in
  B) [ -s "$L/B/B-small.plcp" ] || bash docs/research/runs/outside_bot/small/get.sh "$L/B" 4 || exit 1;;
  *) bash "$HERE/programs/files.sh" "$f" || exit 1;;
esac; done
READ="read=never-all-in+near-all-in&map=1"
BIG="blueprint:$BIG_FILE?tables=$L/k200&$READ" A="blueprint:$L/base.bps?tables=$L/base&$READ" O="blueprint:$L/other.bps?tables=$L/other&$READ" B="plcp:$L/B/B-small.plcp?tables=$L/B/buckets-200" \
  OUT=$L/rows/$PART FORKS=$BIN/examples/forks bash "$HERE/programs/match.sh" $PIECES || exit 1
to=$HERE/rows/$PART; mkdir -p "$to"; tar czf "$to/rows.tar.gz" -C "$L/rows/$PART" . && cp "$L/steps.txt" "$to/files.txt" 2> /dev/null
echo "PART $PART DONE, unread: commit $to"
