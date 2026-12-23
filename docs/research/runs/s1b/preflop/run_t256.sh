#!/bin/bash
# S1b.0's next free check (T256.md): continue Q_re from its 128M checkpoint to 256M (bin-pre,
# spec_reraises.json), and R (B at 64M) from its 64M checkpoint to 128M and 256M (bin/blueprint,
# ../p_lab/spec.json) in a copy of its folder; record the files' sha256s; then play Q_re256,
# R256 and R128 at the seven training tables against R exactly as t1 and t128 did (60,000 hands
# a table, seed 1,302,811 + the table's place, --jobs 4), so each deck pairs with the earlier
# runs. A stage counts as done once latest.txt names its file; a table once its reduced result
# is moved into place. The script can be stopped and started again.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
W=$(dirname "$(realpath "$0")")
REPO=$(cd "$W/../../../../.." && pwd)
OUT=$W/results/t256
F=$S/files/pre/t256
K10=/root/abstraction/k10
RULES=never-all-in+near-all-in
RC=$S/runs/lab-cont
mkdir -p "$OUT" "$F"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

# 0. Checks: binaries and bindings as recorded; R's folder copied once, checkpoint checked.
[ "$(sha256sum "$S/bin-pre/blueprint" | cut -c1-8)" = 454839cf ] || { echo "bin-pre moved"; exit 1; }
[ "$(sha256sum "$S/bin/blueprint" | cut -c1-8)" = d4f951b7 ] || { echo "bin moved"; exit 1; }
SO=$("$PY" -c 'import pokerscribe_engine, os; print(os.path.join(os.path.dirname(pokerscribe_engine.__file__), "pokerscribe_engine.abi3.so"))' 2>/dev/null || true)
[ -n "$SO" ] && [ "$(sha256sum "$SO" | cut -c1-8)" = 242f8d01 ] || { echo "bindings moved: $SO"; exit 1; }
if [ ! -f "$RC/copied.json" ]; then
  log "copy-R"
  mkdir -p "$RC"
  cp "$S/runs/lab/checkpoint.ckpt" "$S/runs/lab/latest.txt" "$S/runs/lab/spec.json" \
     "$S/runs/lab/log.jsonl" "$S/runs/lab/stages.jsonl" "$RC/"
  ln -f "$S/runs/lab/strategy-64000000.bps" "$RC/strategy-64000000.bps"
  a=$(sha256sum "$S/runs/lab/checkpoint.ckpt" | cut -d' ' -f1)
  b=$(sha256sum "$RC/checkpoint.ckpt" | cut -d' ' -f1)
  [ "$a" = "$b" ] || { echo "checkpoint copy differs"; exit 1; }
  echo "{\"R64_checkpoint\":\"$a\",\"at\":\"$(date -u +%FT%TZ)\"}" > "$RC/copied.json"
  cp "$RC/copied.json" "$OUT/r_copy.json"
fi

# 1. Training, a stage at a time, resident memory every 30 s.
train() {  # name binary spec dir until
  local name=$1 bin=$2 spec=$3 dir=$4 until=$5
  grep -qx "strategy-$until.bps" <(cat "$dir/latest.txt"; echo) && return 0
  log "train-$name-$until"
  "$bin" train --spec "$spec" --dir "$dir" --until "$until" >> "$OUT/train.jsonl" &
  local pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"arm\":\"$name\",\"until\":$until,\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$OUT/mem.jsonl"
    sleep 30
  done
  wait "$pid"
  grep -qx "strategy-$until.bps" <(cat "$dir/latest.txt"; echo) || { echo "$name $until: latest.txt not updated"; exit 1; }
}
for u in 192000000 256000000; do
  train Qre "$S/bin-pre/blueprint" "$W/spec_reraises.json" "$S/runs/pre-reraises" "$u"
done
for u in 128000000 192000000 256000000; do
  train R "$S/bin/blueprint" "$REPO/docs/research/runs/s1b/p_lab/spec.json" "$RC" "$u"
done

# 2. The files' sha256s, before any table run.
declare -A FILE=(
  [R]=$S/runs/lab/strategy-64000000.bps
  [Qre256]=$S/runs/pre-reraises/strategy-256000000.bps
  [R256]=$RC/strategy-256000000.bps
  [R128]=$RC/strategy-128000000.bps
)
if [ ! -f "$OUT/files.json" ]; then
  {
    echo "{"
    for a in R Qre256 R256 R128; do echo "\"$a\":\"$(sha256sum "${FILE[$a]}" | cut -d' ' -f1)\","; done
    echo "\"at\":\"$(date -u +%FT%TZ)\"}"
  } > "$OUT/files.json"
fi

# 3. The tables: Q_re256, then R256, then R128.
agent() { echo "blueprint:${FILE[$1]}?tables=$K10&read=$RULES&map=1"; }
TABLES=(mixed stations nits tags lags maniacs fish247)
for a in Qre256 R256 R128; do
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
