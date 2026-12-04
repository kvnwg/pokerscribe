#!/bin/bash
# The pilot's tables and arena again (pilot.sh's tables hung: compare.py --jobs forks after
# loading the strategy, and a forked worker waits forever in search6's first search; the
# arena's names were wrong). Each table is its own compare.py process with --jobs 1, four at
# a time: compare.py gives the same hands at any --jobs (run_paired), and CPU seconds are
# each process's own (bash `time`, user + sys).
set -uo pipefail
P=$(dirname "$(realpath "$0")")
L=$(dirname "$P")
REPO=$(dirname "$L")/wt25   # the f3421cc checkout (tools as the binaries)
T=/root/abstraction/k10
SRCH=$L/bin/search.f3421cc
cd "$L"
R="blueprint:lab_r0.bps?read=never-all-in&map=1"
RT="lab_r0.bps?read=never-all-in"
S="search6:lab_r0.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_r0.bps.leaf&map=1"
export TIMEFORMAT='{"wall": %R, "user": %U, "sys": %S}'
step() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$P/steps.jsonl"; }
one() {
  local TB=$1
  { time python3 "$REPO/tools/compare.py" "$S" 120 --base "$R" --tables "$TB" --seed 1301516 --jobs 1 \
      --save "$P/table-$TB.json" > "$P/table-$TB.out" 2> "$P/table-$TB.err" ; } 2> "$P/table-$TB.time"
  echo "exit=$?" >> "$P/table-$TB.time"
}
export -f one
export P REPO S R
TABLES=$(cd "$REPO" && python3 -c "import sys; sys.path.insert(0,'tools'); import simulate; print(' '.join(simulate.TUNING_TABLES))")
step "tables (jobs 1, four at a time): $TABLES"
printf '%s\n' $TABLES | xargs -P 4 -I{} bash -c 'one {}'
step arena
{ time "$SRCH" table-match --strategies "$RT,$S" --map on --deals 50 --seed 1301517 --tables "$T" --threads 4 \
    --out "$P/arena.json" > "$P/arena.out" 2> "$P/arena.err" ; } 2> "$P/arena.time"
echo "exit=$?" >> "$P/arena.time"
step done
