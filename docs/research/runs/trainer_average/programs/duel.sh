#!/bin/bash
# duel.sh OUT SEED DEALS FROM PAIRS : both seatings of each pair (X.bps:Y.bps,...) on the same deals, in 4 shards of one thread each.
# A line for each shard and pair is added to OUT.
set -u
V=/root/lab-target/release/examples/vec_lab; OUT=$1; SEED=$2; N=$(($3 / 4)); FROM=$4; PAIRS=$5
for i in 0 1 2 3; do "$V" duel --spec /root/run/spec.json --rows /root/run/rows.bin --pairs "$PAIRS" --deals $N --from $((FROM + i * N)) --seed "$SEED" > "$OUT.$i.part" 2> "$OUT.$i.err" & done; wait
cat "$OUT".?.part >> "$OUT" && rm -f "$OUT".?.part; cat "$OUT".?.err; rm -f "$OUT".?.err
