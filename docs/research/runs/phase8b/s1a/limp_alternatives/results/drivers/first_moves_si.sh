#!/bin/bash
# Extra (e)'s description: first_moves.py for S without its over-limps against S, raw, on E1's
# deals at stations, fish247 and mixed (run by hand after after3.sh, 3 Dec 2026).
SP=$SP
PY=$SP/venv/bin/python
cd /home/user/pokerscribe/docs/research/runs/phase8b/s1a/limp_alternatives
S=$(python3 -c "import json;print(json.load(open('$SP/lab/eval/files.json'))['S'])")
for t in stations:1301702 fish247:1301707 mixed:1301701; do
  tb=${t%%:*}; sd=${t##*:}
  $PY first_moves.py "blueprint:$SP/lab/S/strategy-64000000-b.bps" "blueprint:$S" --table $tb --hands 20004 \
      --seed $sd --jobs 4 --no-own-limp --json $SP/lab/eval/diag/Si-$tb.json > $SP/lab/eval/diag/Si-$tb.out 2>&1
done
