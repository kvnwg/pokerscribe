#!/bin/bash
# Arm P (the addendum, as amended): S's preflop leaf tables, then S and P in the arena on E3's deals.
set -uo pipefail
SP=$SP
LAB=$SP/lab; OUT=$LAB/eval; PY=$SP/venv/bin/python
D=/home/user/pokerscribe/docs/research/runs/phase8b/s1a/limp_alternatives
until grep -q '"step":"done"' $OUT/steps.jsonl 2>/dev/null; do sleep 60; done
S=$(python3 -c "import json;print(json.load(open('$OUT/files.json'))['S'])")
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
if [ ! -f $S.pfleaf ]; then
  log p-leaf
  t0=$(date +%s)
  timeout 7200 $SP/pfs/engine/target/release/search leaf --strategy $S --start flop --deals 16000000 \
      --seed 1301741 --threads 4 > $OUT/p_leaf.out 2>&1
  echo "{\"p_leaf_exit\":$?,\"seconds\":$(( $(date +%s) - t0 ))}" >> $OUT/steps.jsonl
fi
if [ -f $S.pfleaf ] && [ ! -f $OUT/e3/arena_p.json ]; then
  log p-arena
  PYTHONPATH=$SP/pfs_py $PY $D/arena.py --deals 20000 --seed 1301731 --out $OUT/e3/arena_p.json \
      S=blueprint:$S P=pfsearch:$S > $OUT/e3/arena_p.out 2>&1
fi
log p-done
