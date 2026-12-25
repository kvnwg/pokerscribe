#!/bin/bash
# The 440 sessions of ../EXAM_KINDS_2.md: ten rounds, each 20 sessions at the amateurs and 12 at formula and learned. What is there isn't played again.
#   ROOM=engine/target/release/examples/room FILE='K-3600.bps?tables=k200&map=1' OUT=rows bash run.sh
set -eu; mkdir -p "$OUT"
O="salt=1&home=seat"; V="credit=7.5&agree=off&bluffs=agree"
ARMS="$O&pays=0.06&credit=7.5,$O&pays=0.15&$V,$O&pays=0.20&$V,$O&pays=0.20&$V&kinds=GTDRP"
for i in $(seq 0 9); do for x in amateur:1318512:20 formula:1318511:12 learned:1318513:12; do
  IFS=: read -r k cards n <<< "$x"; f=$(printf "$OUT/%s-%03d" $k $((i * n))); [ -s $f.csv ] && continue
  "$ROOM" --file "$FILE" --arms "$ARMS" --table $k --tables 1316684 --seed $cards --first $((i * n)) --sessions $n --hands 300 --price 60 --threads 4 --out $f.part > $f.txt 2>&1
  mv $f.part $f.csv; echo "$(date -u +%T) $f" >> "$OUT/steps.txt"
done; done
