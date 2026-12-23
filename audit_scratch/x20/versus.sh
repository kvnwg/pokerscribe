#!/bin/bash
# AUDIT scratch, $0. The practice files of X19 (and any other pair) against doubles of single real people (another form than
# the players they practised with; people and hands of other files).   bash X/audit_scratch/x20/versus.sh X "P25=13000000 P50=9000000"
set -uo pipefail
X=$1; W=${W:-/root/pop}; OUT=$PWD/scratch/pop/results/X20; mkdir -p "$OUT"; T=${THREADS:-4}; D=$X/audit_scratch/x20
(cd "$D" && RUSTFLAGS="-C target-cpu=native" cargo build --release) > "$W/build20.log" 2>&1 || { echo "BUILD FAILED"; tail -20 "$W/build20.log"; exit 2; }
E=$W/E/strategy-22000000.bps
for a in $2; do n=${a%%=*}; k=${a##*=}
  for s in small big; do "$D/target/release/x20" --versus yes --bp "$W/$n/strategy-$k.bps,$E" --tables "$W/k10" --bots "$D/pops/$s-even.bin" --doubles-file "$D/pops/doubles-$s-even2.bin" --hands 300000 --seed 8200 --threads "$T"; done | tee "$OUT/$n-doubles.txt"
done
date -u +"%FT%TZ all done"
