#!/bin/bash
# (b)'s timing pilot (docs/research/runs/s1b/b_lab/PREREG.md, "Timing pilot, never pooled"):
# S and R at each of the seven training tables (120 hands, compare.py, seed 1,301,516, 4 jobs),
# the arena (S at one seat among five R, 50 deals, seed 1,301,517) and LBR6-wide-T against S
# (20 deals, seed 1,301,518). CPU seconds by bash's `time` (user + sys of the children).
set -uo pipefail
P=$(dirname "$(realpath "$0")")
L=$(dirname "$P")
REPO=$(dirname "$L")/wt25   # the f3421cc checkout (tools as the binaries)
T=/root/abstraction/k10
SRCH=$L/bin/search.f3421cc
cd "$L"
R="blueprint:lab_r0.bps?read=never-all-in&map=1"
RT="lab_r0.bps?read=never-all-in"   # table-match: a file name, mapped by --map on
S="search6:lab_r0.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_r0.bps.leaf&map=1"
TIMEFORMAT='{"wall": %R, "user": %U, "sys": %S}'
step() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$P/steps.jsonl"; }
TABLES=$(cd "$REPO" && python3 -c "import sys; sys.path.insert(0,'tools'); import simulate; print(' '.join(simulate.TUNING_TABLES))")
ONLY=${ONLY:-tables arena lbr6}
for TB in $TABLES; do
  [[ " $ONLY " == *" tables "* ]] || break
  step "table $TB"
  { time python3 "$REPO/tools/compare.py" "$S" 120 --base "$R" --tables "$TB" --seed 1301516 --jobs 4 \
      --save "$P/table-$TB.json" > "$P/table-$TB.out" 2> "$P/table-$TB.err" ; } 2> "$P/table-$TB.time"
  echo "exit=$?" >> "$P/table-$TB.time"
done
if [[ " $ONLY " == *" arena "* ]]; then
step arena
{ time "$SRCH" table-match --strategies "$RT,$S" --map on --deals 50 --seed 1301517 --tables "$T" --threads 4 \
    --out "$P/arena.json" > "$P/arena.out" 2> "$P/arena.err" ; } 2> "$P/arena.time"
echo "exit=$?" >> "$P/arena.time"
fi
if [[ " $ONLY " == *" lbr6 "* ]]; then
step lbr6
{ time "$SRCH" lbr6 --against "$S" --settings wide-t --players 6 --deals 20 --seed 1301518 --threads 4 \
    --tables "$T" --out "$P/lbr6.json" > "$P/lbr6.out" 2> "$P/lbr6.err" ; } 2> "$P/lbr6.time"
echo "exit=$?" >> "$P/lbr6.time"
fi
step done
