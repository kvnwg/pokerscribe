#!/bin/bash
# A share of the matches of ../PLAN.md on a machine of its own. $0, 4 cores, 15 GB of memory. From the repository's root, on this branch:
#   bash docs/research/runs/pluribus_yardstick/programs/helper.sh NUMBER        (the same command goes on after a stop)
#   1   the two bots against each other               needs nothing more
#   2   the yardstick at the three weak tables        needs nothing more. On the hands of the search match, which plays `full` there: table numbers 150 to 499 (0 to 149 are the main machine's)
#   3   the yardstick with ten times the time         needs the outside bot's small file. A machine that played `outside` or `explain` of the search match has it;
#                                                     else it makes it (28.3 GB fetched twice, an hour, 11 GB of memory)
#   4,5 D (`full` held to the moves its book knows) and the yardstick face to face, both rows on each of the two machines, ../PLAN.md, "D face to face".
#                                                     needs nothing more. Before it counts, one practice number a row is compared with d_practice.txt to the last digit
# First the best file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=), as for the search match. It never goes into a repository.
# It builds the engine and the 200 card groups (10 minutes, not again if the search match left them), plays 80 practice hands a row (it stops if a row's practice fails, ../PLAN.md),
# then counted hands until UNTIL, and packs its rows UNREAD into
# docs/research/runs/pluribus_yardstick/rows/NUMBER/. Commit that folder. Nothing else runs beside it.
set -uo pipefail
M=${1:?the number of the machine: 1 to 5}; HERE=$PWD/docs/research/runs/pluribus_yardstick; L=${L:-$HOME/yardstick}; OLD=$HOME/search-road; mkdir -p "$L"
case $M in 4|5) UNTIL=${UNTIL:-2026-12-26T13:34:00Z};; esac      # no number is begun after this, and one takes up to some minutes
export UNTIL=${UNTIL:-2026-12-26T12:00:00Z}
case $M in 1) ROWS="among-yards among-ours";; 2) ROWS="formula amateur learned";; 3) ROWS=ten;; 4|5) ROWS=;; *) echo "1 to 5"; exit 1;; esac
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
if [ "$M" -ge 4 ]; then
  to=$HERE/rows/d-$M; mkdir -p "$to"
  OUT=$L/practice-d bash "$HERE/programs/d.sh" practice && python3 "$HERE/programs/d_read.py" --same "$L/practice-d" | tee "$to/practice.txt"
  grep -q "PRACTICE PASSED" "$to/practice.txt" || { echo "this machine doesn't play the same digits: tell the manager, count nothing"; exit 1; }
  bash "$HERE/programs/d.sh" $((1000 * (M - 2))) || exit 1       # numbers 2000 and on, 3000 and on; the main machine has 1000 and on
  rm -f "$OUT"/*.err; tar czf "$to/rows.tar.gz" -C "$OUT" . && echo "MACHINE $M DONE, unread: commit $to" && exit 0
  exit 1
fi
for r in $ROWS; do
  OUT=$L/practice SEED=1319124 bash "$HERE/programs/match.sh" $r:$((1000 * M)):4 && python3 "$HERE/programs/check.py" "$L/practice/$r-$((1000 * M))-4.jsonl" | tee "$L/practice/$r.txt"
  grep -q "PRACTICE PASSED" "$L/practice/$r.txt" || exit 1
done
[ "$M" = 2 ] && { FROM=${FROM:-150}; TO=500; } || { FROM=$((1000 * M)); TO=$((FROM + 1000)); }       # number 2 is paired with 500 numbers a kind of the search match; the main machine plays 0 to 149
SIZE=20; [ "$M" = 3 ] && SIZE=8       # `ten` is slow: short pieces, so that the clock is kept
PIECES=; for ((i = FROM; i < TO; i += SIZE)); do for r in $ROWS; do PIECES="$PIECES $r:$i:$SIZE"; done; done
bash "$HERE/programs/match.sh" $PIECES || exit 1
to=$HERE/rows/$M; mkdir -p "$to"; tar czf "$to/rows.tar.gz" -C "$OUT" . && cp "$L"/practice/*.txt "$to/" && echo "MACHINE $M DONE, unread: commit $to"
