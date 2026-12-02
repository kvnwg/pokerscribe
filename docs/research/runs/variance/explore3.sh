#!/bin/bash
# Exploratory runs, third batch (not pre-registered): shared randomness heads-up, on the same
# lineup and seed as hu-16m-vs-4m (explore2.sh), after the six-max pair (seed 9102) showed
# it cuts the hands by about 30%.
set -euo pipefail
cd "$(dirname "$0")/../../../../engine"
LAB=${LAB:?set LAB to a scratch folder}
OUT=$(cd ../docs/research/runs/variance && pwd)/explore
X=./target/release/examples/six_max_lab
$X match --files $LAB/hu/strategy-4000000.bps,$LAB/hu/strategy-16000000.bps --lineup 1,0 \
   --stack-bb 200 --deals 500000 --seed 9122 --threads 4 --shared-randomness on \
   --out "$OUT/hu-16m-vs-4m-shared.json" --rows "$LAB/hu-16m-vs-4m-shared.bin" \
   2> "$OUT/hu-16m-vs-4m-shared.log"
echo "done hu-shared"
