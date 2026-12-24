#!/bin/bash
# S1b step 3(a)'s pilot (PREREG.md, "3(a)'s sizes by the pilot's rule"): LBR6-wide-T against A
# (200 deals, seed 1,302,802) and A against R at each of the seven training tables (120 hands,
# seed 1,302,803), run alone so its times are the projection's. Never pooled with the judged
# runs. Then `pilot_a.py` reads it: the stops (an illegal action, a crash, a table where A
# loses by more than 3 SE) and the sizes N_E and N_T. Each step is skipped when its result is
# there. The binaries: results/binaries_sha256.txt.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
SEARCH=${SEARCH:-$S/bin-pf/search}
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
W=$(dirname "$(realpath "$0")")
# The checkout whose tools/compare.py plays pfsearch: names (PR #205) and the bindings built
# from it (a folder for PYTHONPATH), when they aren't this checkout's and the venv's.
REPO=${REPO:-$(cd "$W/../../../../.." && pwd)}
[ -n "${PE:-}" ] && export PYTHONPATH=$PE
OUT=$W/results/pilot_a
F=$S/files/pre
K10=/root/abstraction/k10
RULES=never-all-in+near-all-in
B=$S/runs/lab/strategy-64000000.bps
mkdir -p "$OUT" "$F"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

[ -f "$B.pfleaf" ] || { echo "no preflop leaf tables at $B.pfleaf"; exit 1; }

if [ ! -f "$OUT/E-A.json" ]; then
  log E-A
  s=$(date +%s%N)
  "$SEARCH" lbr6 --against "pfsearch:$B?read=$RULES" --tables "$K10" --settings wide-t \
     --deals 200 --seed 1302802 --threads 4 --load map \
     --out "$OUT/E-A.json.tmp" --deal-rows "$OUT/E-A.csv" > "$OUT/E-A.out" 2>&1
  echo "{\"wall_ms\":$(( ($(date +%s%N) - s) / 1000000 ))}" > "$OUT/E-A.time.json"
  mv "$OUT/E-A.json.tmp" "$OUT/E-A.json"
fi

A="pfsearch:$B?tables=$K10&read=$RULES&map=1"
R="blueprint:$B?tables=$K10&read=$RULES&map=1"
for t in mixed stations nits tags lags maniacs fish247; do
  [ -f "$OUT/T-A-$t.json" ] && continue
  log "T-A-$t"
  s=$(date +%s%N)
  (cd "$REPO" && "$PY" tools/compare.py --shared-cards "$A" 120 --base "$R" --tables "$t" --seed 1302803 \
     --jobs 4 --save "$F/pilot-T-A-$t.json" > "$OUT/T-A-$t.out" 2>&1)
  echo "{\"wall_ms\":$(( ($(date +%s%N) - s) / 1000000 ))}" > "$OUT/T-A-$t.time.json"
  "$PY" "$W/../p_lab/reduce_tables.py" "$F/pilot-T-A-$t.json" "$OUT/T-A-$t.json.tmp"
  mv "$OUT/T-A-$t.json.tmp" "$OUT/T-A-$t.json"
done
log done
