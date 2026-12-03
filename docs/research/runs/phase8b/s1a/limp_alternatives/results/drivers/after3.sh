#!/bin/bash
# Extra (e): S never over-limps (--no-own-limp on S, under a second path) against S; after after2.sh.
SP=$SP
LAB=$SP/lab; OUT=$LAB/eval; PY=$SP/venv/bin/python
D=/home/user/pokerscribe/docs/research/runs/phase8b/s1a/limp_alternatives
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
until grep -q '"step":"after2-done"' $OUT/steps.jsonl 2>/dev/null; do sleep 30; done
mkdir -p $OUT/e1s
S=$(python3 -c "import json;print(json.load(open('$OUT/files.json'))['S'])")
S2=$LAB/S/strategy-64000000-b.bps
HANDS=$(cat $OUT/hands.txt)
cd /home/user/pokerscribe
for t in mixed stations nits tags lags maniacs fish247; do
  for twin in none fold; do
    o=$OUT/e1s/Si-$twin-$t.json
    [ -f $o ] && continue
    log "e1s-Si-$twin-$t"
    $PY $D/limp_tables.py "blueprint:$S2" "blueprint:$S" --tables $t --hands $HANDS --seed 1301701 --twin $twin \
        --no-own-limp --jobs 4 --out $o > $o.out 2>&1
  done
done
log after3-done
