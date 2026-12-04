#!/bin/bash
# Stage 2(c) of S1a's cheap limp handling, second trainings (experiments.md, "S1a: cheap
# approximate limp handling, Stage 2(c) second trainings, pre-registered"): S' and M' with new
# training seeds, then the runs in the pre-registered order. Every step is skipped when its
# output is there, so the script can be started again after a restart.
#
#   SP=<scratchpad> bash run_stage2c.sh
set -euo pipefail
SP=${SP:?set SP to the scratchpad}
LAB=$SP/lab; PY=$SP/venv/bin/python; REPO=/home/user/pokerscribe
D=$REPO/docs/research/runs/phase8b/s1a/limps_approx
OLD=$REPO/docs/research/runs/phase8b/s1a/limp_alternatives
OUT=$SP/s1a; mkdir -p $OUT/c2
LBR=$REPO/engine/target/release/lbr6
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
  log "c2/$(basename $o .json)"
  $PY $D/approx_tables.py "$1" "$2" --tables $TABLES --hands 20004 "${@:3}" --jobs 4 --out $o.tmp > $o.out 2>&1
  mv $o.tmp $o
}
lbr() { # out, agent, seed
  [ -f $1 ] && return
  log "c2/$(basename $1 .json)"
  $LBR --against "$2" --settings wide-t --deals 4000 --seed $3 --threads 4 --out $1.tmp --deal-rows ${1%.json}.csv \
      > ${1%.json}.out 2>&1
  mv $1.tmp $1
}

# The specs: Stage 1's, with the new training seeds (1,301,301 for S', 1,301,302 for M')
for pair in S:S2:1301301 M:M2:1301302; do
  IFS=: read -r from to seed <<< "$pair"
  [ -f $LAB/$to.json ] || python3 -c "
import json, sys
s = json.load(open('$LAB/$from.json')); s['training']['seed'] = $seed
json.dump(s, open('$LAB/$to.json', 'w'), indent=1)"
done

# S' to 64M, 120M, 180M; M' along M's session points, plus 120M
train S2 64000000; train S2 120000000; train S2 180000000
for until in 8000000 16000000 45000000 64000000 120000000 180000000; do train M2 $until; done
S64=$LAB/S/strategy-64000000.bps
S2_64=$LAB/S2/strategy-64000000.bps; S2_180=$LAB/S2/strategy-180000000.bps; M2_180=$LAB/M2/strategy-180000000.bps

# 1. the primary reading's run scores (against Stage 1's S64)
tables $OUT/c2/S2_180_S64.json "blueprint:$S2_180" "blueprint:$S64" --seed 1301311
tables $OUT/c2/M2_180_S64.json "blueprint:$M2_180" "blueprint:$S64" --seed 1301311
# 2. P2'
tables $OUT/c2/M2_S2.json "blueprint:$M2_180" "blueprint:$S2_180" --seed 1301311
tables $OUT/c2/M2_S2_twin.json "blueprint:$M2_180" "blueprint:$S2_180" --seed 1301311 --twin fold
# 3. X'
tables $OUT/c2/S2_180_S2_64.json "blueprint:$S2_180" "blueprint:$S2_64" --seed 1301311
tables $OUT/c2/S2_180_S2_64_twin.json "blueprint:$S2_180" "blueprint:$S2_64" --seed 1301311 --twin fold
# 4. P1'
tables $OUT/c2/M2_180_S2_64.json "blueprint:$M2_180" "blueprint:$S2_64" --seed 1301311

# LBR6-wide-T (Stage 1's deals) and the arena
lbr $OUT/c2/lbr6_S2_64.json "blueprint:$S2_64" 1301341
lbr $OUT/c2/lbr6_S2_180.json "blueprint:$S2_180" 1301341
lbr $OUT/c2/lbr6_M2_180.json "blueprint:$M2_180" 1301341
if [ ! -f $OUT/c2/arena.json ]; then
  log c2/arena
  $PY $OLD/arena.py --deals 20000 --seed 1301351 --out $OUT/c2/arena.json S2_64=blueprint:$S2_64 \
      S2_180=blueprint:$S2_180 M2_180=blueprint:$M2_180 "route_all2=route:$S2_64;$M2_180;all" \
      > $OUT/c2/arena.out 2>&1
fi
log c2/done
