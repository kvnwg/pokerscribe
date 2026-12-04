#!/bin/bash
# Stage 2(b) of S1a's cheap limp handling, a coarse patch (experiments.md, "S1a: cheap
# approximate limp handling, Stage 2(b) a coarse patch, pre-registered"): the k5 tables, M5 to
# 180M, then the runs in the pre-registered order. Waits for Stage 2(c)'s "c2/done". Every step
# is skipped when its output is there, so the script can be started again after a restart.
#
#   SP=<scratchpad> bash run_stage2b.sh
set -euo pipefail
SP=${SP:?set SP to the scratchpad}
LAB=$SP/lab; PY=$SP/venv/bin/python; REPO=/home/user/pokerscribe
D=$REPO/docs/research/runs/phase8b/s1a/limps_approx
OLD=$REPO/docs/research/runs/phase8b/s1a/limp_alternatives
OUT=$SP/s1a; mkdir -p $OUT/b2
K5=/root/abstraction/k5; K10=/root/abstraction/k10
TABLES=mixed,stations,nits,tags,lags,maniacs,fish247
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
trained() { grep -q "\"run\": \"$1\", \"until\": $2, .*\"exit\": 0" $LAB/train.jsonl 2>/dev/null; }
train() { # run, iterations: one session of train_lab.py (CPU seconds logged), the lab's binary
  trained $1 $2 && return
  log "train-$1-$2"
  (cd $LAB && python3 train_lab.py ./blueprint-bin $1.json $1 $2 train.jsonl)
}
tables() { # out, other, base, more options: approx_tables.py on the seven training tables
  local o=$1; shift
  [ -f $o ] && return
  log "b2/$(basename $o .json)"
  $PY $D/approx_tables.py "$1" "$2" --tables $TABLES --hands 20004 "${@:3}" --jobs 4 --out $o.tmp > $o.out 2>&1
  mv $o.tmp $o
}

until grep -q '"step":"c2/done"' $OUT/steps.jsonl; do sleep 60; done

# The k5 tables: the k10 build's settings but the bucket count, checked before training
if [ ! -f $K5/flop.abs ]; then
  log b2/k5-tables
  $REPO/engine/target/release/abstraction-build build --out $K5.tmp --buckets 5 > $OUT/b2/k5_build.out 2>&1
  mv $K5.tmp $K5
fi
python3 - "$K10/build_log.jsonl" "$K5/build_log.jsonl" <<'EOF'
import json, sys
def norm(x):
    if isinstance(x, dict):
        return {k: ("N" if k in ("buckets", "buckets_asked") else norm(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [norm(v) for v in x]
    return x
def settings(path):
    return [norm(json.loads(l)["settings"]) for l in open(path)]
assert settings(sys.argv[1]) == settings(sys.argv[2]), "k5's build settings differ from k10's beyond the buckets"
print("k5 settings = k10 settings but the buckets")
EOF
[ -f $LAB/M5.json ] || python3 -c "
import json
s = json.load(open('$LAB/M.json')); s['abstraction'] = '$K5'
json.dump(s, open('$LAB/M5.json', 'w'), indent=1)"

for until in 8000000 16000000 45000000 64000000 120000000 180000000; do train M5 $until; done
S64=$LAB/S/strategy-64000000.bps; M180=$LAB/M/strategy-180000000.bps; M5=$LAB/M5/strategy-180000000.bps

# 1. M5 against S64 on P2's deals (pairs with the extra's M180 against S64)
tables $OUT/b2/M5_S64.json "blueprint:$M5" "blueprint:$S64" --seed 1301311
# 2. the repeat on fresh deals: M5 and M180 against S64
tables $OUT/b2/M5_S64_rep.json "blueprint:$M5" "blueprint:$S64" --seed 1301361
tables $OUT/b2/M180_S64_rep.json "blueprint:$M180" "blueprint:$S64" --seed 1301361
# 3. the arena (Stage 1's seed)
if [ ! -f $OUT/b2/arena.json ]; then
  log b2/arena
  $PY $OLD/arena.py --deals 20000 --seed 1301351 --out $OUT/b2/arena.json "route_all_k5=route:$S64;$M5;all" \
      > $OUT/b2/arena.out 2>&1
fi
# 4. the audit of M's tree
tables $OUT/b2/audit_M180.json "blueprint:$M180" "blueprint:$M180" --seed 1301311 --audit
if [ ! -f $OUT/b2/audit_M180_summary.json ]; then
  log b2/audit_summary
  $PY $D/audit.py $OUT/b2/audit_M180.json --strategy "blueprint:$M180" --out $OUT/b2/audit_M180_summary.json \
      > $OUT/b2/audit_M180_summary.out 2>&1
fi
log b2/done
