#!/bin/bash
# Exploratory runs (not pre-registered), seeds 9101 on: the six-max lab blueprints
# (six_max_lab example: six-lean at 100bb, 9 buckets after the flop) and the arena bots.
# Rows go to $LAB (not kept in the repo: about 100 MB a match); the reports and
# tools/variance.py's output are kept here.
set -euo pipefail
cd "$(dirname "$0")/../../../../engine"
LAB=${LAB:?set LAB to a scratch folder}
OUT=$(cd ../docs/research/runs/variance && pwd)/explore
mkdir -p "$OUT"
BP=$LAB/bp
X=./target/release/examples/six_max_lab
run() { # name files lineup deals seed [extra]
  local name=$1; shift
  $X match --files "$1" --lineup "$2" --deals "$3" --seed "$4" --threads 4 \
     --out "$OUT/$name.json" --rows "$LAB/$name.bin" 2> "$OUT/$name.log"
  echo "done $name"
}
run six-identical-4m   $BP/strategy-4000000.bps,$BP/strategy-4000000.bps  1,0,0,0,0,0 200000 9101
run six-16m-among-4m   $BP/strategy-4000000.bps,$BP/strategy-16000000.bps 1,0,0,0,0,0 200000 9102
run six-16m-among-1m   $BP/strategy-1000000.bps,$BP/strategy-16000000.bps 1,0,0,0,0,0 200000 9103
./target/release/arena --agents mixed,mixed-loose --players 6 --deals 200000 --seed 9104 \
   --threads 4 --out "$OUT/six-bots.json" --rows "$LAB/six-bots.bin" > "$OUT/six-bots.log"
echo "done six-bots"
