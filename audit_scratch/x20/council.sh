#!/bin/bash
# AUDIT scratch, $0. The council of opponent models on a strong lab file: our file plays, and a move is changed only when every
# make of model agrees that it pays. At each table the first council leaves the table's own make out; the second has all four.
#   bash X/audit_scratch/x20/council.sh X BASE.bps K10_DIR OTHER.bps OUT_DIR SEED SECS "TABLES"
set -uo pipefail
X=$1; B=$2; K=$3; OTHER=$4; OUT=$5; SEED=$6; SECS=$7; D=$X/audit_scratch/x20; T=${THREADS:-4}; mkdir -p "$OUT"
(cd "$D" && RUSTFLAGS="-C target-cpu=native" cargo build --release) > "$OUT/build.log" 2>&1 || { echo "BUILD FAILED"; tail -20 "$OUT/build.log"; exit 2; }
C="--bp $B --tables $K --library $D/pops/small-even.bin,$D/pops/big-even.bin --netlib $D/pops/doubles-big-even2.bin --threads $T --secs $SECS"
i=0
for t in $8; do i=$((i+1)); n=$t; x=""; a=GTDR
  case $t in
    real-average|real-five|recs|recmix) a=GTD,GTDR;;
    doubles-big) n=doubles; x="--doubles-file $D/pops/doubles-big-odd2.bin"; a=GTR,GTDR;;
    doubles-small) n=doubles; x="--doubles-file $D/pops/doubles-small-odd2.bin"; a=GTR,GTDR;;
    types-big) n=types; x="--bots $D/pops/big-odd.bin"; a=GDR,GTDR;;
    types-small) n=types; x="--bots $D/pops/small-odd.bin"; a=GDR,GTDR;;
    stations|mixed|nits|tags|lags|maniacs|fish247) a=TDR,GTDR;;
    sensible-tag|file) a=GTDR;;
    other) n=file; x="--opp $OTHER"; a=GTDR;;
  esac
  "$D/target/release/x20" --council yes $C --table $n $x --arms $a --seed $((SEED+i)) 2>> "$OUT/err.txt" | sed "s/^{/{\"name\": \"$t\", /" | tee -a "$OUT/council.jsonl"
done
date -u +"%FT%TZ all done" | tee -a "$OUT/steps.txt"
