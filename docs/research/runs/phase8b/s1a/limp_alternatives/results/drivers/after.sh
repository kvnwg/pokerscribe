#!/bin/bash
# After the pre-registered E1 to E3: the Mac dry run (alone, for its times), arm P (alone, for its
# 2-hour rule), then L's repeat on the fresh seeds (an extra: G(L) came out negative, not material).
set -uo pipefail
SP=$SP
LAB=$SP/lab; OUT=$LAB/eval; PY=$SP/venv/bin/python; REPO=/home/user/pokerscribe
D=$REPO/docs/research/runs/phase8b/s1a/limp_alternatives
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> $OUT/steps.jsonl; }
until grep -q '"step":"done"' $OUT/steps.jsonl 2>/dev/null; do sleep 30; done
# 1. The Mac dry run: the full-size Mark 3 stand-in, under an 8 GiB cap, as Kevin's commands run it.
if [ ! -f $SP/macdry/work/results.zip ]; then
  log macdry
  cd $REPO
  $PY $D/mac_limps.py --file $SP/mark3-standin.bps --standin --tables-k200 $SP/k200 --k10 $SP/macdry/k10 \
      --work $SP/macdry/work --train-until 4000000 --hands 2004 --cap-gb 8 \
      check k10 train tables report pack > $SP/macdry/run.log 2>&1
  log macdry-done
fi
# 2. Arm P.
bash $LAB/run_p.sh > $LAB/run_p.out 2>&1
# 3. L's repeat on seeds 1,301,711 to 1,301,717, original and twin.
mkdir -p $OUT/e1r
S=$(python3 -c "import json;print(json.load(open('$OUT/files.json'))['S'])")
L=$(python3 -c "import json;print(json.load(open('$OUT/files.json'))['L'])")
HANDS=$(cat $OUT/hands.txt)
for t in mixed stations nits tags lags maniacs fish247; do
  for twin in none fold; do
    o=$OUT/e1r/L-$twin-$t.json
    [ -f $o ] && continue
    log "e1r-L-$twin-$t"
    $PY $D/limp_tables.py "blueprint:$L" "blueprint:$S" --tables $t --hands $HANDS --seed 1301711 --twin $twin \
        --jobs 4 --out $o > $o.out 2>&1
  done
done
log after-done
