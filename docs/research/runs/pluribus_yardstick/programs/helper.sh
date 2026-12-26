#!/bin/bash
# A share of the matches of ../PLAN.md on a machine of its own. $0, 4 cores, 15 GB of memory. From the repository's root, on this branch:
#   bash docs/research/runs/pluribus_yardstick/programs/helper.sh NUMBER        (the same command goes on after a stop)
#   1   the two bots against each other               needs nothing more
#   2   the yardstick at the three weak tables        needs nothing more. On the hands of the search match, which plays `full` there: table numbers 150 to 499 (0 to 149 are the main machine's)
#   3   the yardstick with ten times the time         needs the outside bot's small file. A machine that played `outside` or `explain` of the search match has it;
#                                                     else it makes it (28.3 GB fetched twice, an hour, 11 GB of memory)
# First the best file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=), as for the search match. It never goes into a repository.
# It builds the engine and the 200 card groups (10 minutes, not again if the search match left them), plays 80 practice hands a row (it stops if a row's practice fails, ../PLAN.md),
# then counted hands until UNTIL, and packs its rows UNREAD into
# docs/research/runs/pluribus_yardstick/rows/NUMBER/. Commit that folder. Nothing else runs beside it.
set -uo pipefail
M=${1:?the number of the machine: 1, 2 or 3}; HERE=$PWD/docs/research/runs/pluribus_yardstick; L=${L:-$HOME/yardstick}; OLD=$HOME/search-road; mkdir -p "$L"
export UNTIL=${UNTIL:-2026-12-26T12:00:00Z}
case $M in 1) ROWS="among-yards among-ours";; 2) ROWS="formula amateur learned";; 3) ROWS=ten;; *) echo "1, 2 or 3"; exit 1;; esac
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
[ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE is another file"; exit 1; }
(cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks) || exit 1
BIN=$PWD/engine/target/release; K=$L/k200
[ -s "$OLD/k200/flop.abs" ] && K=$OLD/k200
[ -s "$K/flop.abs" ] || "$BIN/abstraction-build" build --out "$K" --buckets 200 --threads 4 || exit 1
export FORKS=$BIN/examples/forks OUT=$L/rows/$M BIG="blueprint:$BIG_FILE?tables=$K&read=never-all-in+near-all-in&map=1"
if [ "$M" = 3 ]; then
  D=$L/B; [ -s "$OLD/B/B-small.plcp" ] && D=$OLD/B
  [ -s "$D/B-small.plcp" ] || bash docs/research/runs/outside_bot/small/get.sh "$D" 4 || exit 1
  export B="plcp:$D/B-small.plcp?tables=$D/buckets-200"
fi
for r in $ROWS; do
  OUT=$L/practice SEED=1319124 bash "$HERE/programs/match.sh" $r:$((1000 * M)):4 && python3 "$HERE/programs/check.py" "$L/practice/$r-$((1000 * M))-4.jsonl" | tee "$L/practice/$r.txt"
  grep -q "PRACTICE PASSED" "$L/practice/$r.txt" || exit 1
done
[ "$M" = 2 ] && { FROM=${FROM:-150}; TO=500; } || { FROM=$((1000 * M)); TO=$((FROM + 1000)); }       # number 2 is paired with 500 numbers a kind of the search match; the main machine plays 0 to 149
PIECES=; for ((i = FROM; i < TO; i += 20)); do for r in $ROWS; do PIECES="$PIECES $r:$i:20"; done; done
bash "$HERE/programs/match.sh" $PIECES || exit 1
to=$HERE/rows/$M; mkdir -p "$to"; tar czf "$to/rows.tar.gz" -C "$OUT" . && cp "$L"/practice/*.txt "$to/" && echo "MACHINE $M DONE, unread: commit $to"
