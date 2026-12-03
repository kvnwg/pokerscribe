#!/bin/bash
SP=$SP
F=$SP/lab/eval/files.json; cd /home/user/pokerscribe
S=$(python3 -c "import json;print(json.load(open('$F'))['S'])")
for a in L M; do
  Y=$(python3 -c "import json;print(json.load(open('$F'))['$a'])")
  $SP/venv/bin/python docs/research/runs/phase8b/s1a/limp_alternatives/first_moves.py blueprint:$Y blueprint:$S \
    --table stations --hands 20004 --seed 1301702 --jobs 2 --json $SP/lab/eval/diag/$a-stations.json > $SP/lab/eval/diag/$a-stations.out 2>&1
done
echo diag-done >> $SP/lab/eval/diag/done.txt
