#!/bin/bash
# One development run of the sampling work (n0-fix-development seeds only, never a result):
#   dev.sh GAME CONFIG SEED LENGTH [ANCHOR]
# CONFIG is a file in configs/ (without .json); the run goes to runs/GAME/CONFIG-SEED.
set -e
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../../../.." && pwd)
game=$1; cfg=$2; seed=$3; len=$4
case $game in kuhn2|kuhn3) L=16777216;; leduc2) L=67108864;; leduc3) L=134217728;; esac
anchor=${5:-$L}
out="$here/runs/$game/$cfg-$seed"
mkdir -p "$out"
cd "$repo"
exec python -m tools.n0.train --game "$game" --config "$here/configs/$cfg.json" --seed "$seed" \
  --length "$len" --anchor "$anchor" --every $((anchor / 16)) --cap-hours 100 --out "$out" >> "$out/log.txt" 2>&1
