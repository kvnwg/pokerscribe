#!/bin/bash
# The pre-registered evaluations (experiments.md), after train_matched.py: each result is skipped
# if already there, so the script can be started again.
set -euo pipefail
SP=$SP
LAB=$SP/lab; PY=$SP/venv/bin/python; REPO=/home/user/pokerscribe
D=$REPO/docs/research/runs/phase8b/s1a/limp_alternatives
OUT=$LAB/eval; mkdir -p $OUT/e1 $OUT/e2 $OUT/e3
LBR=$REPO/engine/target/release/lbr6
until grep -q '"run": "M", "matched": true' $LAB/train.jsonl 2>/dev/null; do sleep 60; done
file() { python3 -c "import json;print([l for l in map(json.loads,open('$LAB/train.jsonl')) if l['run']=='$1' and l.get('exit')==0][-1]['train']['strategy'])"; }
S=$LAB/$(file S); L=$LAB/$(file L); F=$LAB/$(file F); M=$LAB/$(file M)
echo "{\"S\":\"$S\",\"L\":\"$L\",\"F\":\"$F\",\"M\":\"$M\"}" > $OUT/files.json
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
HANDS=20004
[ -f $OUT/hands.txt ] && HANDS=$(cat $OUT/hands.txt)
TABLES="mixed stations nits tags lags maniacs fish247"
e1() { # agent file, twin, table
  local o=$OUT/e1/$1-$3-$4.json
  [ -f $o ] && return
  log "e1-$1-$3-$4"
  local t0=$(date +%s)
  $PY $D/limp_tables.py "blueprint:$2" "blueprint:$S" --tables $4 --hands $HANDS --seed 1301701 --twin $3 \
      --jobs 4 --out $o > $o.out 2>&1
  local dt=$(( $(date +%s) - t0 ))
  if [ ! -f $OUT/hands.txt ]; then
    if [ $dt -gt 720 ]; then echo 10002 > $OUT/hands.txt; HANDS=10002; rm $o; e1 "$@"; else echo 20004 > $OUT/hands.txt; fi
  fi
}
for a in L M F; do
  eval f=\$$a
  for t in $TABLES; do e1 $a $f none $t; e1 $a $f fold $t; done
done
for a in S L F M; do
  eval f=\$$a
  o=$OUT/e2/$a.json
  [ -f $o ] && continue
  log "e2-$a"
  $LBR --against "blueprint:$f" --settings wide-t --deals 4000 --seed 1301721 --threads 4 --out $o \
      --deal-rows $OUT/e2/$a.csv > $OUT/e2/$a.out 2>&1
done
if [ ! -f $OUT/e3/arena.json ]; then
  log e3
  $PY $D/arena.py --deals 20000 --seed 1301731 --out $OUT/e3/arena.json S=blueprint:$S L=blueprint:$L \
      F=blueprint:$F M=blueprint:$M > $OUT/e3/arena.out 2>&1
fi
log done
