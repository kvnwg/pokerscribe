#!/bin/bash
# S1b step 3(b)'s follow-up on trade-off t1 (T1.md): the 32M files of Q_re and Q_op at the seven
# training tables against R, exactly as the 64M readings' T (run_b.sh: 60,000 hands a table,
# seed 1,302,811 + the table's place, --jobs 4), so that each deck pairs with the 64M runs'.
# Then B16 and B32, B's own 16M and 32M files, as the calibration (the manager's yes). ARMS
# names the arms, all four by default. A table whose result is there is skipped, so the script can be stopped and
# started again. Big files stay in the scratch directory; results go to results/t1/.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
W=$(dirname "$(realpath "$0")")
REPO=$(cd "$W/../../../../.." && pwd)
OUT=$W/results/t1
F=$S/files/pre/t1
K10=/root/abstraction/k10
RULES=never-all-in+near-all-in
mkdir -p "$OUT" "$F"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

declare -A FILE=(
  [R]=$S/runs/lab/strategy-64000000.bps
  [Qre32]=$S/runs/pre-reraises/strategy-32000000.bps
  [Qop32]=$S/runs/pre-opens/strategy-32000000.bps
  [B16]=$S/runs/lab/strategy-16000000.bps
  [B32]=$S/runs/lab/strategy-32000000.bps
)
agent() { echo "blueprint:${FILE[$1]}?tables=$K10&read=$RULES&map=1"; }

TABLES=(mixed stations nits tags lags maniacs fish247)
for a in ${ARMS:-Qre32 Qop32 B16 B32}; do
  [ -n "${FILE[$a]:-}" ] || { echo "unknown arm $a"; exit 1; }
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/T-$a-$t.json" ] && continue
    log "T-$a-$t"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "$(agent "$a")" 60000 --base "$(agent R)" --tables "$t" \
       --seed $((1302811 + k)) --jobs 4 --save "$F/T-$a-$t.json" > "$OUT/T-$a-$t.out" 2>&1)
    "$PY" "$W/../p_lab/reduce_tables.py" "$F/T-$a-$t.json" "$OUT/T-$a-$t.json.tmp"
    mv "$OUT/T-$a-$t.json.tmp" "$OUT/T-$a-$t.json"
  done
done
log done
