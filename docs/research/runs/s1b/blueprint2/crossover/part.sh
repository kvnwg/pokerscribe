#!/bin/bash
# One part of the crossover ladder (PREREG.md, "Containers, order and cost"): a run trained up its
# rungs and read at each one as soon as its file exists, training paused while it reads.
#
#   bash part.sh RUN [TOP]      # RUN one of C_a ... Vlm_c; TOP 1024000000 (default) or 2048000000
#
# Needs setup.sh's checks done (binaries, bindings and k10 in place). Trains the reference R
# first where it is missing (one thread, beside the run's first stages) and checks its checkpoint
# against plan.json before any reading. Every step is skipped when its result is there, so the
# script can be stopped and started again; a stopped reading plays again from its start.
# Small results go to results/RUN/, big files to $XO.
set -euo pipefail
RUN=$1
TOP=${2:-1024000000}
XO=${XO:-/root/xo}
K10=${K10:-/root/abstraction/k10}
PY=${PY:-python3}
W=$(dirname "$(realpath "$0")")
REPO=$(cd "$W/../../../../../.." && pwd)
HANDS=${HANDS:-60000}   # a dry run (DRY=1) may make these small; every judged run uses the defaults
DEALS=${DEALS:-6000}
DRY=${DRY:-0}
if [ "$DRY" = 1 ]; then OUT=${DRY_OUT:?}/$RUN; else OUT=$W/results/$RUN; fi
[ "$DRY" = 1 ] || { [ "$HANDS" = 60000 ] && [ "$DEALS" = 6000 ]; } || { echo "STOP: sizes other than PREREG.md's need DRY=1"; exit 2; }
SAVES=$XO/saves/$RUN
RULES=never-all-in+near-all-in
TABLES=(mixed stations nits tags lags maniacs fish247)
mkdir -p "$OUT" "$SAVES"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\",\"host\":\"$(hostname)\"}" >> "$OUT/steps.jsonl"; }
want() { "$PY" -c "import json,sys; p=json.load(open('$W/plan.json')); print(eval(sys.argv[1]))" "$1"; }
stop() { echo "STOP: $*"; log "STOP: $*"; exit 2; }

[ -f "$W/specs/$RUN.json" ] || stop "no spec for $RUN"
[ "$(sha256sum "$W/specs/$RUN.json" | cut -c1-64)" = "$(want "p['runs']['$RUN']['spec_sha256']")" ] || stop "spec of $RUN differs from plan.json"
for b in blueprint lbr6; do
  [ "$(sha256sum "$XO/bin/$b" | cut -c1-64)" = "$(want "p['binaries_sha256']['$b']")" ] || stop "$b differs from plan.json"
done
[ "$(sha256sum "$XO/pe/pokerscribe_engine.abi3.so" | cut -c1-64)" = "$(want "p['binaries_sha256']['bindings']")" ] || stop "bindings differ from plan.json"

# The reference: trained here on one thread if missing (beside the run's first stages), then
# checked. R's spec is fixed, so every container's R is the same file, bit for bit.
RFILE=$XO/runs/R/strategy-64000000.bps
r_pid=
while [ ! -f "$RFILE" ] && pgrep -f "specs/R.json" > /dev/null; do sleep 60; done  # R already training here
if [ ! -f "$RFILE" ]; then
  log "train-R"
  bash "$W/train.sh" R 64000000 > "$XO/train-R.log" 2>&1 &
  r_pid=$!
fi
r_ready() {
  [ -n "$r_pid" ] && { wait "$r_pid" || stop "R's training failed"; r_pid=; }
  local want_ck got
  want_ck=$(want "p['reference']['checkpoint_sha256']")
  if [ "$DRY" != 1 ]; then
    [ "$want_ck" != "None" ] || stop "plan.json has no checkpoint sha256 for R yet"
    got=$(sha256sum "$XO/runs/R/checkpoint.ckpt" | cut -c1-64)
    [ "$got" = "$want_ck" ] || stop "R's checkpoint is $got, not $want_ck"
  fi
  [ -f "$OUT/R-train.jsonl" ] || cp "$W/results/R/train.jsonl" "$OUT/R-train.jsonl" 2>/dev/null || true
}
agent() { echo "blueprint:$1?tables=$K10&read=$RULES&map=1"; }

file_sha_ok() { # the strategy file's sha256 as train.sh recorded it when it was written
  local f=$1 until=$2 rec
  rec=$("$PY" -c "
import json,sys
s=[json.loads(l) for l in open('$OUT/train.jsonl') if '\"done\"' in l]
s=[d['sha256'] for d in s if d.get('done')==$until]
print(s[-1] if s else '')")
  [ -n "$rec" ] && [ "$(sha256sum "$f" | cut -c1-64)" = "$rec" ]
}

read_rung() { # rung
  local rung=$1 f=$XO/runs/$RUN/strategy-$1.bps k t
  file_sha_ok "$f" "$rung" || stop "$f: sha256 differs from train.jsonl's record"
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/T-$rung-$t.json" ] && continue
    r_ready
    log "T-$rung-$t"
    (cd "$REPO" && PYTHONPATH="$XO/pe" "$PY" tools/compare.py --shared-cards "$(agent "$f")" "$HANDS" --base "$(agent "$RFILE")" \
       --tables "$t" --seed $((1302891 + k)) --jobs 4 --save "$SAVES/T-$rung-$t.json.tmp" > "$OUT/T-$rung-$t.out.tmp" 2>&1) \
       || stop "compare.py failed: $RUN $rung $t"
    mv "$SAVES/T-$rung-$t.json.tmp" "$SAVES/T-$rung-$t.json"
    mv "$OUT/T-$rung-$t.out.tmp" "$OUT/T-$rung-$t.out"
    "$PY" "$W/../../p_lab/reduce_tables.py" "$SAVES/T-$rung-$t.json" "$OUT/T-$rung-$t.json.tmp"
    mv "$OUT/T-$rung-$t.json.tmp" "$OUT/T-$rung-$t.json"
  done
  if [ ! -f "$OUT/E-$rung.json" ]; then
    log "E-$rung"
    "$XO/bin/lbr6" --against "blueprint:$f?read=$RULES" --tables "$K10" --settings wide-t \
       --deals "$DEALS" --seed 1302898 --threads 4 --load map \
       --out "$SAVES/E-$rung.json.tmp" --deal-rows "$SAVES/E-$rung.csv" > "$OUT/E-$rung.out" 2>&1 \
       || stop "lbr6 failed: $RUN $rung"
    "$PY" -c "
import json,sys
d=json.load(open('$SAVES/E-$rung.json.tmp'))
sys.exit(0 if d['illegal_lbr6']==0 and d['illegal_opponents']==0 else 3)" || stop "illegal action in LBR6: $RUN $rung"
    gzip -cf "$SAVES/E-$rung.csv" > "$OUT/E-$rung.csv.gz"
    mv "$SAVES/E-$rung.json.tmp" "$OUT/E-$rung.json"
  fi
  file_sha_ok "$f" "$rung" || stop "$f changed during its reading"
  log "read-$rung done"
}

for rung in 64000000 256000000 512000000 1024000000 2048000000; do
  [ "$rung" -le "$TOP" ] || break
  if [ ! -f "$XO/runs/$RUN/strategy-$rung.bps" ]; then
    log "train-$rung"
    bash "$W/train.sh" "$RUN" "$rung" > "$XO/train-$RUN.log" 2>&1 || stop "training $RUN to $rung failed"
  fi
  [ -f "$OUT/E-$rung.json" ] && [ -f "$OUT/T-$rung-fish247.json" ] && continue
  read_rung "$rung"
done
[ -n "$r_pid" ] && wait "$r_pid"
log "part $RUN to $TOP done"
echo "part $RUN to $TOP done"
