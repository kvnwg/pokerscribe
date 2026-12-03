#!/bin/bash
# Extra (d): alternative (i), never limp ourselves, for L, M and F on E1's deals; after after.sh.
SP=$SP
LAB=$SP/lab; OUT=$LAB/eval; PY=$SP/venv/bin/python
D=/home/user/pokerscribe/docs/research/runs/phase8b/s1a/limp_alternatives
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
until grep -q '"step":"after-done"' $OUT/steps.jsonl 2>/dev/null; do sleep 30; done
mkdir -p $OUT/e1i
S=$(python3 -c "import json;print(json.load(open('$OUT/files.json'))['S'])")
HANDS=$(cat $OUT/hands.txt)
cd /home/user/pokerscribe
for a in L M F; do
  Y=$(python3 -c "import json;print(json.load(open('$OUT/files.json'))['$a'])")
  for t in mixed stations nits tags lags maniacs fish247; do
    for twin in none fold; do
      o=$OUT/e1i/$a-$twin-$t.json
      [ -f $o ] && continue
      log "e1i-$a-$twin-$t"
      $PY $D/limp_tables.py "blueprint:$Y" "blueprint:$S" --tables $t --hands $HANDS --seed 1301701 --twin $twin \
          --no-own-limp --jobs 4 --out $o > $o.out 2>&1
    done
  done
done
log after2-done
