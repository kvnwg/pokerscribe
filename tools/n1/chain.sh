#!/bin/bash
# N1's remaining registered steps in one detached chain (PREREG Addendum 2's schedule), safe to
# rerun after a restart: finished runs and written reads are skipped, stopped runs resume.
#   1. the HU20 gate's 3 runs on 3 cores; on the fourth, the pilot (one thread), then the
#      push-or-fold gates;
#   2. once Addendum 3 (Te) is committed, the reads: push-or-fold, the gate's head-to-head
#      (the first seed on one thread, timed), its exploiter condition, its verdict.
# Usage: setsid nohup tools/n1/chain.sh LOGDIR < /dev/null &   (LOGDIR/chain.log, LOGDIR/done)
set -u
cd "$(dirname "$0")/../.."
L=${1:?log directory}
mkdir -p "$L"
say() { echo "$(date -u +%FT%TZ) $*" >> "$L/chain.log"; }
py() { python3 -W ignore -m "$@"; }
rm -f "$L/done"
say "chain start"
py tools.n1.queue gate --game hu20 --form ff --workers 3 >> "$L/gate_queue.log" 2>&1 &
G=$!
( py tools.n1.read pilot --form ff --threads 1 > "$L/pilot.out" 2>&1; say "pilot exit $?"
  py tools.n1.queue pf-gate --games pf20 pf10 --workers 1 >> "$L/pf_queue.log" 2>&1; say "pf-gate queue exit $?" ) &
P=$!
wait $G; say "gate queue exit $?"
wait $P
until git show HEAD:docs/research/runs/n1/PREREG.md | grep -q "^### Addendum 3"; do sleep 300; done
say "Addendum 3 committed; reads start"
for r in "pf" "gate-h2h --form ff" "gate-lbr --form ff" "gate --form ff"; do
  py tools.n1.read $r --threads 4 > "$L/read_${r%% *}.out" 2>&1; say "read $r exit $?"
done
say "chain done"; touch "$L/done"
