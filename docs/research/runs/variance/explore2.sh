#!/bin/bash
# Exploratory runs, second batch (not pre-registered): shared randomness on the six-max lab
# blueprints, a lineup whose five can't report their chances (as B0 in G4), the heads-up
# lab blueprints (trained here first: the rich menu at 200bb, 9 buckets after the flop).
set -euo pipefail
cd "$(dirname "$0")/../../../../engine"
LAB=${LAB:?set LAB to a scratch folder}
OUT=$(cd ../docs/research/runs/variance && pwd)/explore
BP=$LAB/bp
X=./target/release/examples/six_max_lab
$X match --files $BP/strategy-4000000.bps,$BP/strategy-16000000.bps --deals 200000 --seed 9102 \
   --threads 4 --shared-randomness on --out "$OUT/six-16m-among-4m-shared.json" \
   --rows "$LAB/six-16m-among-4m-shared.bin" 2> "$OUT/six-16m-among-4m-shared.log"
echo "done shared"
./target/release/arena --agents tag,mixed --players 6 --deals 200000 --seed 9105 \
   --threads 4 --out "$OUT/six-mixed-among-tag.json" --rows "$LAB/six-mixed-among-tag.bin" \
   > "$OUT/six-mixed-among-tag.log"
echo "done mixed-among-tag"
$X train --out $LAB/hu --players 2 --stack-bb 200 --menu rich --stages 1000000,4000000,16000000 \
   --threads 4 --seed 1 > "$OUT/hu-train.log"
echo "done hu-train"
for spec in "hu-identical-16m 16000000 16000000 9121" "hu-16m-vs-4m 4000000 16000000 9122" "hu-16m-vs-1m 1000000 16000000 9123"; do
  set -- $spec
  $X match --files $LAB/hu/strategy-$2.bps,$LAB/hu/strategy-$3.bps --lineup 1,0 --stack-bb 200 \
     --deals 500000 --seed $4 --threads 4 --out "$OUT/$1.json" --rows "$LAB/$1.bin" 2> "$OUT/$1.log"
  echo "done $1"
done
