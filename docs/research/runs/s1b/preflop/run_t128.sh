#!/bin/bash
# S1b.0 option 2's free check (T128.md): continue Q_re's and Q_op's trainings from their 64M
# checkpoints to 128M (train.sh's spec, binary and threads), record the files' sha256s, then
# play each at the seven training tables against R exactly as t1 did (run_t1.sh: 60,000 hands a
# table, seed 1,302,811 + the table's place, --jobs 4), so each deck pairs with the 32M and 64M
# runs'. Stages and tables already done are skipped, so the script can be stopped and started
# again. Big files stay in the scratch directory; results go to results/t128/.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
W=$(dirname "$(realpath "$0")")
REPO=$(cd "$W/../../../../.." && pwd)
OUT=$W/results/t128
F=$S/files/pre/t128
K10=/root/abstraction/k10
RULES=never-all-in+near-all-in
mkdir -p "$OUT" "$F"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

# 1. Training, 64M to 128M, resident memory every 30 s (as train.sh).
for menu in reraises opens; do
  [ -f "$S/runs/pre-$menu/strategy-128000000.bps" ] && continue
  log "train-$menu"
  "$S/bin-pre/blueprint" train --spec "$W/spec_$menu.json" --dir "$S/runs/pre-$menu" \
    --until 128000000 >> "$OUT/train.jsonl" &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"menu\":\"$menu\",\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$OUT/mem.jsonl"
    sleep 30
  done
  wait "$pid"
done

# 2. The files' sha256s, before any table run.
if [ ! -f "$OUT/files.json" ]; then
  qre=$(sha256sum "$S/runs/pre-reraises/strategy-128000000.bps" | cut -d' ' -f1)
  qop=$(sha256sum "$S/runs/pre-opens/strategy-128000000.bps" | cut -d' ' -f1)
  echo "{\"Qre128\":\"$qre\",\"Qop128\":\"$qop\",\"at\":\"$(date -u +%FT%TZ)\"}" > "$OUT/files.json"
fi

# 3. The tables.
declare -A FILE=(
  [R]=$S/runs/lab/strategy-64000000.bps
  [Qre128]=$S/runs/pre-reraises/strategy-128000000.bps
  [Qop128]=$S/runs/pre-opens/strategy-128000000.bps
)
agent() { echo "blueprint:${FILE[$1]}?tables=$K10&read=$RULES&map=1"; }
TABLES=(mixed stations nits tags lags maniacs fish247)
for a in Qre128 Qop128; do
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
