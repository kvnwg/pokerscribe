#!/bin/bash
# AUDIT scratch, $0. The hard questions for the council of opponent models, on the strong lab file. Seat 0 is the council on
# BASE; gain = council minus the file alone on the same deals.
#   bash X/docs/research/runs/audit_2026_12_23/programs/x24/hard.sh X BASE.bps K10_DIR OTHER.bps OUT_DIR SEED SECS "JOBS"
# JOBS: TABLE[:bait=N][:session=N][:secs=N][:opp=FILE]
set -uo pipefail
X=$1; B=$2; K=$3; OTHER=$4; OUT=$5; SEED=$6; SECS=$7; D=$X/docs/research/runs/audit_2026_12_23/programs/x24; P=$X/docs/research/runs/audit_2026_12_23/programs/pops; T=${THREADS:-4}; mkdir -p "$OUT"
(cd "$D" && RUSTFLAGS="-C target-cpu=native" cargo build --release) > "$OUT/build.log" 2>&1 || { echo "BUILD FAILED"; tail -20 "$OUT/build.log"; exit 2; }
i=0
for j in $8; do i=$((i+1)); t=${j%%:*}; n=$t; x=""; s=300; w=$SECS; a=GTDR
  case $t in
    real-average|real-five|recs|recmix) a=GTD,GTDR;;
    doubles-big) n=doubles; x="--doubles-file $P/doubles-big-odd2.bin"; a=GTR,GTDR;;
    doubles-small) n=doubles; x="--doubles-file $P/doubles-small-odd2.bin"; a=GTR,GTDR;;
    stations|mixed|nits|tags|lags|maniacs|fish247) a=TDR,GTDR;;
    other) n=file; x="--opp $OTHER";;
  esac
  for o in $(echo "$j" | tr ':' '\n' | tail -n +2); do case $o in
    bait=*) x="$x --bait ${o#bait=}";;
    session=*) s=${o#session=};;
    secs=*) w=${o#secs=};;
    opp=*) x="$x --opp ${o#opp=}";;
  esac; done
  "$D/target/release/x24" --council yes --bp $B --tables $K --library $P/small-even.bin,$P/big-even.bin --netlib $P/doubles-big-even2.bin --threads $T --secs $w --session $s --table $n $x --arms $a --seed $((SEED+i)) 2>> "$OUT/err.txt" | sed "s|^{|{\"job\": \"$j\", |" | tee -a "$OUT/hard.jsonl"
done
date -u +"%FT%TZ all done" | tee -a "$OUT/steps.txt"
