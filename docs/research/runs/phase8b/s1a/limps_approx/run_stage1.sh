#!/bin/bash
# Stage 1 of S1a's cheap limp handling, in the pre-registered order (experiments.md, "S1a: cheap
# approximate limp handling"): every step is skipped when its output is there, so the script can
# be started again after a restart. The repeats of D's material agents (rule 2) are run by hand
# after D's figures: which agents they are depends on D.
#
#   SP=<scratchpad> bash run_stage1.sh
set -euo pipefail
SP=${SP:?set SP to the scratchpad}
LAB=$SP/lab; PY=$SP/venv/bin/python; REPO=/home/user/pokerscribe
D=$REPO/docs/research/runs/phase8b/s1a/limps_approx
OLD=$REPO/docs/research/runs/phase8b/s1a/limp_alternatives
OUT=$SP/s1a; mkdir -p $OUT/a $OUT/b $OUT/c $OUT/d $OUT/e $OUT/f $OUT/rep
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
  log "$(basename $(dirname $o))/$(basename $o .json)"
  $PY $D/approx_tables.py "$1" "$2" --tables $TABLES --hands 20004 "${@:3}" --jobs 4 --out $o.tmp > $o.out 2>&1
  mv $o.tmp $o
}
lbr() { # out, agent, seed
  [ -f $1 ] && return
  log "lbr6/$(basename $1 .json)"
  $LBR --against "$2" --settings wide-t --deals 4000 --seed $3 --threads 4 --out $1.tmp --deal-rows ${1%.json}.csv \
      > ${1%.json}.out 2>&1
  mv $1.tmp $1
}

# S64 (started before this script, by hand, with the same driver)
until trained S 64000000; do sleep 60; done
S64=$LAB/S/strategy-64000000.bps

# A: the distortion audit (S64 against itself, nothing replayed)
tables $OUT/a/audit.json "blueprint:$S64" "blueprint:$S64" --seed 1301211 --audit
if [ ! -f $OUT/a/summary.json ]; then
  log a/summary
  $PY $D/audit.py $OUT/a/audit.json --strategy "blueprint:$S64" --out $OUT/a/summary.json > $OUT/a/summary.out 2>&1
fi

# M to 45M (#153's sessions: 8M, 16M, 45M)
train M 8000000; train M 16000000; train M 45000000
M45=$LAB/M/strategy-45000000.bps

# E: #153 reproduced (training noise): its deals, its LBR6 and arena seeds
tables $OUT/e/M45.json "blueprint:$M45" "blueprint:$S64" --seed 1301701
tables $OUT/e/M45_twin.json "blueprint:$M45" "blueprint:$S64" --seed 1301701 --twin fold
lbr $OUT/e/lbr6_S64.json "blueprint:$S64" 1301721
lbr $OUT/e/lbr6_M45.json "blueprint:$M45" 1301721
if [ ! -f $OUT/e/arena.json ]; then
  log e/arena
  $PY $OLD/arena.py --deals 20000 --seed 1301731 --out $OUT/e/arena.json S64=blueprint:$S64 M45=blueprint:$M45 \
      > $OUT/e/arena.out 2>&1
fi

# M to 64M and 180M
train M 64000000; train M 180000000
M64=$LAB/M/strategy-64000000.bps; M180=$LAB/M/strategy-180000000.bps

# C: the curve (class A of each M against S64) and the twins
tables $OUT/c/M45.json "blueprint:$M45" "blueprint:$S64" --seed 1301211
tables $OUT/c/M64.json "blueprint:$M64" "blueprint:$S64" --seed 1301211
tables $OUT/c/M180.json "blueprint:$M180" "blueprint:$S64" --seed 1301211
tables $OUT/c/M45_twin.json "blueprint:$M45" "blueprint:$S64" --seed 1301211 --twin fold
tables $OUT/c/M180_twin.json "blueprint:$M180" "blueprint:$S64" --seed 1301211 --twin fold

# D: the scopes, the translation and the router's identity check
for scope in pre post one hupost; do
  tables $OUT/d/route_$scope.json "route:$S64;$M180;$scope" "blueprint:$S64" --seed 1301211
done
tables $OUT/d/limp_hu.json "blueprint:$S64?read=limp-hu" "blueprint:$S64" --seed 1301211
if [ ! -f $OUT/d/route_all_mixed.json ]; then
  log d/route_all_mixed
  $PY $D/approx_tables.py "route:$S64;$M180;all" "blueprint:$S64" --tables mixed --hands 20004 --seed 1301211 \
      --jobs 4 --out $OUT/d/route_all_mixed.json.tmp > $OUT/d/route_all_mixed.out 2>&1
  mv $OUT/d/route_all_mixed.json.tmp $OUT/d/route_all_mixed.json
fi

# B: the first decision facing a limp, four forced actions
for how in fold limp iso1 iso2; do
  tables $OUT/b/$how.json "blueprint:$S64" "blueprint:$S64" --seed 1301211 --force $how
done

# S to 180M, then M180 against S180 (equal iterations). The seeds of every step from here on moved
# from the first block (1,301,2xx) to 1,301,3xx on 3 Dec 2026, before they ran: the first block
# overlapped s1a-repair-screen-free-check (experiments.md, the pre-registration's amendment).
train S 180000000
S180=$LAB/S/strategy-180000000.bps
tables $OUT/c/M180_S180.json "blueprint:$M180" "blueprint:$S180" --seed 1301311
tables $OUT/c/M180_S180_twin.json "blueprint:$M180" "blueprint:$S180" --seed 1301311 --twin fold

# F: LBR6-wide-T and the arena
lbr $OUT/f/lbr6_S64.json "blueprint:$S64" 1301341
lbr $OUT/f/lbr6_S180.json "blueprint:$S180" 1301341
lbr $OUT/f/lbr6_M180.json "blueprint:$M180" 1301341
lbr $OUT/f/lbr6_route_all.json "route:$S64;$M180;all" 1301341
lbr $OUT/f/lbr6_limp_hu.json "blueprint:$S64?read=limp-hu" 1301341
if [ ! -f $OUT/f/arena.json ]; then
  log f/arena
  $PY $OLD/arena.py --deals 20000 --seed 1301351 --out $OUT/f/arena.json S64=blueprint:$S64 S180=blueprint:$S180 \
      M180=blueprint:$M180 "route_all=route:$S64;$M180;all" "limp_hu=blueprint:$S64?read=limp-hu" \
      > $OUT/f/arena.out 2>&1
fi

# The fixed repeats, fresh deals
tables $OUT/rep/M180.json "blueprint:$M180" "blueprint:$S64" --seed 1301221
tables $OUT/rep/M180_twin.json "blueprint:$M180" "blueprint:$S64" --seed 1301221 --twin fold
tables $OUT/rep/limp_hu.json "blueprint:$S64?read=limp-hu" "blueprint:$S64" --seed 1301321
log done
