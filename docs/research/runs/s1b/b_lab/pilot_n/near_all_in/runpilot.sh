#!/bin/bash
# (b)'s checks on the build from main at #192's merge (S1b, 4 Dec 02:40 UTC):
#   runpilot.sh eq  SHORT   the equivalence check: N alone, as pilot_n (92c2147) ran it, tags only,
#                           seeds 1,301,541 (tables), 1,301,542 (arena), 1,301,543 (LBR6), into eq_SHORT;
#   runpilot.sh reg SHORT   the registered pilot: read=never-all-in+near-all-in on both arms, all seven
#                           tables at 120 hands on 1,301,544, arena 50 deals on 1,301,545, LBR6-wide-T
#                           20 deals on 1,301,539, into pilot_nn; nothing else on the machine.
# search is bin/search.SHORT, the bindings $SP/pySHORT (on PYTHONPATH only), the tools $SP/wtSHORT.
# Same shape as pilot_n/pilot.sh. Never pooled with judged runs.
set -uo pipefail
MODE=${1:?eq or reg}; SHORT=${2:?commit}
B=$(dirname "$(realpath "$0")")
L=$(dirname "$B")
SP=$(dirname "$L")
TOOLS=$SP/wt$SHORT/tools
T=/root/abstraction/k10
SRCH=$B/search.$SHORT
export PYTHONPATH=$SP/py$SHORT
BIND=$PYTHONPATH/pokerscribe_engine/pokerscribe_engine.abi3.so
case $MODE in
  eq) P=$L/eq_$SHORT; READ=never-all-in; TS=1301541; AS=1301542; LS=1301543; TABLES=tags ;;
  reg) P=$L/pilot_nn; READ=never-all-in+near-all-in; TS=1301544; AS=1301545; LS=1301539
       TABLES=$(cd "$TOOLS/.." && python3 -c "import sys; sys.path.insert(0,'tools'); import simulate; print(' '.join(simulate.TUNING_TABLES))") ;;
  *) echo "eq or reg" >&2; exit 2 ;;
esac
mkdir -p "$P"
cd "$L"
R="blueprint:lab_n.bps?read=$READ&map=1"
RT="lab_n.bps?read=$READ"
S="search6:lab_n.bps?read=$READ&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1"
export TIMEFORMAT='{"wall": %R, "user": %U, "sys": %S}'
step() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$P/steps.jsonl"; }
step "start $MODE: search $(sha256sum "$SRCH" | cut -d' ' -f1), bindings $(sha256sum "$BIND" | cut -d' ' -f1) (imported from $(python3 -c 'import pokerscribe_engine, os; print(os.path.dirname(pokerscribe_engine.__file__))')), lab_n.bps $(sha256sum lab_n.bps | cut -d' ' -f1), lab_n.bps.leaf $(sha256sum lab_n.bps.leaf | cut -d' ' -f1), tools $(git -C "$TOOLS/.." rev-parse HEAD)$(git -C "$TOOLS/.." status --porcelain | grep -q . && echo ' (dirty)'); read=$READ; load $(cut -d' ' -f1-3 /proc/loadavg), other processes over 5% CPU: $(ps -eo pcpu=,comm= | awk '$1 > 5 {printf "%s ", $2}')"
one() {
  local TB=$1
  { time python3 "$TOOLS/compare.py" "$S" 120 --base "$R" --tables "$TB" --seed "$TS" --jobs 1 \
      --save "$P/table-$TB.json" > "$P/table-$TB.out" 2> "$P/table-$TB.err" ; } 2> "$P/table-$TB.time"
  echo "exit=$?" >> "$P/table-$TB.time"
}
export -f one
export P TOOLS S R TS TIMEFORMAT PYTHONPATH
step "tables (jobs 1, four at a time): $TABLES"
printf '%s\n' $TABLES | xargs -P 4 -I{} bash -c 'one {}'
step arena
{ time "$SRCH" table-match --strategies "$RT,$S" --map on --deals 50 --seed "$AS" --tables "$T" --threads 4 \
    --out "$P/arena.json" > "$P/arena.out" 2> "$P/arena.err" ; } 2> "$P/arena.time"
echo "exit=$?" >> "$P/arena.time"
step lbr6
{ time "$SRCH" lbr6 --against "$S" --settings wide-t --players 6 --deals 20 --seed "$LS" --threads 4 \
    --tables "$T" --out "$P/lbr6.json" > "$P/lbr6.out" 2> "$P/lbr6.err" ; } 2> "$P/lbr6.time"
echo "exit=$?" >> "$P/lbr6.time"
step done
