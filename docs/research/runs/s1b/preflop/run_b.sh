#!/bin/bash
# S1b step 3(b)'s readings (PREREG.md, "Conditions and seeds"), in its order: E (LBR6-wide-T)
# against R, Q_re and Q_op on one seed, then T (the seven training tables) for Q_re and Q_op
# against R. Each step is skipped when its result is there, so the script can be stopped and
# started again (a stopped step plays again from its start). Big files stay in the scratch
# directory; results (small) go to results/. The binaries: results/binaries_sha256.txt.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
L=$S/bin-read/lbr6
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
W=$(dirname "$(realpath "$0")")
REPO=$(cd "$W/../../../../.." && pwd)
OUT=$W/results
F=$S/files/pre
K10=/root/abstraction/k10
RULES=never-all-in+near-all-in
mkdir -p "$OUT" "$F"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

declare -A FILE=(
  [R]=$S/runs/lab/strategy-64000000.bps
  [Qre]=$S/runs/pre-reraises/strategy-64000000.bps
  [Qop]=$S/runs/pre-opens/strategy-64000000.bps
)
agent() { echo "blueprint:${FILE[$1]}?tables=$K10&read=$RULES&map=1"; }

E() { # arm
  [ -f "$OUT/E-$1.json" ] && return
  log "E-$1"
  "$L" --against "blueprint:${FILE[$1]}?read=$RULES" --tables "$K10" --settings wide-t \
     --deals 12000 --seed 1302801 --threads 4 --load map \
     --out "$OUT/E-$1.json.tmp" --deal-rows "$F/E-$1.csv" > "$OUT/E-$1.out" 2>&1
  gzip -kf "$F/E-$1.csv" && mv "$F/E-$1.csv.gz" "$OUT/"
  mv "$OUT/E-$1.json.tmp" "$OUT/E-$1.json"
}

TABLES=(mixed stations nits tags lags maniacs fish247)
T() { # arm
  local k t
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/T-$1-$t.json" ] && continue
    log "T-$1-$t"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "$(agent "$1")" 60000 --base "$(agent R)" --tables "$t" \
       --seed $((1302811 + k)) --jobs 4 --save "$F/T-$1-$t.json" > "$OUT/T-$1-$t.out" 2>&1)
    "$PY" "$W/../p_lab/reduce_tables.py" "$F/T-$1-$t.json" "$OUT/T-$1-$t.json.tmp"
    mv "$OUT/T-$1-$t.json.tmp" "$OUT/T-$1-$t.json"
  done
}

for a in R Qre Qop; do E "$a"; done
for a in Qre Qop; do T "$a"; done
log done
