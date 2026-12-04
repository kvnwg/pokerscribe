#!/bin/bash
# (b)'s timing pilot on the unpurified 64M lab file with N (lab_n.bps, read=never-all-in), as S1b
# asked on 4 Dec 01:52 UTC after Kevin took P off S1b's default (#190): the same shape as
# ../pilot/pilot2.sh, with the 92c2147 search binary and 92c2147's compare.py (f3421cc's
# bindings, PYTHONPATH unset) for everything, nothing else on the machine.
#   tables: compare.py S 120 --base R, seed 1,301,541, one --jobs 1 process a table, four at a time;
#   arena:  S at one seat among five R, 50 deals, seed 1,301,542, --threads 4;
#   lbr6:   LBR6-wide-T against S, 20 deals, seed 1,301,543, --threads 4.
# Never pooled with judged runs. CPU seconds are each process's own (bash `time`, user + sys).
set -uo pipefail
unset PYTHONPATH
P=$(dirname "$(realpath "$0")")
L=$(dirname "$P")
SP=$(dirname "$L")
TOOLS=$SP/wt_shards/tools
T=/root/abstraction/k10
SRCH=$L/bin/search.92c2147.real
BIND=/usr/local/lib/python3.13/site-packages/pokerscribe_engine/pokerscribe_engine.abi3.so
cd "$L"
R="blueprint:lab_n.bps?read=never-all-in&map=1"
RT="lab_n.bps?read=never-all-in"
S="search6:lab_n.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1"
export TIMEFORMAT='{"wall": %R, "user": %U, "sys": %S}'
step() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$P/steps.jsonl"; }
step "start: search $(sha256sum "$SRCH" | cut -d' ' -f1), bindings $(sha256sum "$BIND" | cut -d' ' -f1), lab_n.bps $(sha256sum lab_n.bps | cut -d' ' -f1), lab_n.bps.leaf $(sha256sum lab_n.bps.leaf | cut -d' ' -f1), tools $(git -C "$TOOLS/.." rev-parse HEAD)$(git -C "$TOOLS/.." status --porcelain | grep -q . && echo ' (dirty)'); load $(cut -d' ' -f1-3 /proc/loadavg), other processes over 5% CPU: $(ps -eo pcpu=,comm= | awk '$1 > 5 {printf "%s ", $2}')"
one() {
  local TB=$1
  { time python3 "$TOOLS/compare.py" "$S" 120 --base "$R" --tables "$TB" --seed 1301541 --jobs 1 \
      --save "$P/table-$TB.json" > "$P/table-$TB.out" 2> "$P/table-$TB.err" ; } 2> "$P/table-$TB.time"
  echo "exit=$?" >> "$P/table-$TB.time"
}
export -f one
export P TOOLS S R TIMEFORMAT
TABLES=$(cd "$TOOLS/.." && python3 -c "import sys; sys.path.insert(0,'tools'); import simulate; print(' '.join(simulate.TUNING_TABLES))")
step "tables (jobs 1, four at a time): $TABLES"
printf '%s\n' $TABLES | xargs -P 4 -I{} bash -c 'one {}'
step arena
{ time "$SRCH" table-match --strategies "$RT,$S" --map on --deals 50 --seed 1301542 --tables "$T" --threads 4 \
    --out "$P/arena.json" > "$P/arena.out" 2> "$P/arena.err" ; } 2> "$P/arena.time"
echo "exit=$?" >> "$P/arena.time"
step lbr6
{ time "$SRCH" lbr6 --against "$S" --settings wide-t --players 6 --deals 20 --seed 1301543 --threads 4 \
    --tables "$T" --out "$P/lbr6.json" > "$P/lbr6.out" 2> "$P/lbr6.err" ; } 2> "$P/lbr6.time"
echo "exit=$?" >> "$P/lbr6.time"
step done
