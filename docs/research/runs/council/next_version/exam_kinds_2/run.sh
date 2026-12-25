#!/bin/bash
# The sessions of ../EXAM_KINDS_2.md, in rounds of 20 sessions at the amateurs and 12 at formula and learned. What is there isn't played again.
#   ROOM=engine/target/release/examples/room FILE='mwi.bps?tables=k60&map=1' OUT=rows FROM=10 TO=19 bash run.sh 'WORDS' ['WORDS' ...]
# The program plays the plain file beside every form, and the same hands and dice for each of them, also in a run of its own.
set -eu; mkdir -p "$OUT"; ARMS=$(IFS=,; echo "$*")
for i in $(seq ${FROM:-0} ${TO:-9}); do for x in amateur:1318512:20 formula:1318511:12 learned:1318513:12; do
  IFS=: read -r k cards n <<< "$x"; f=$(printf "$OUT/%s-%03d" $k $((i * n))); [ -s $f.csv ] && continue
  "$ROOM" --file "$FILE" --arms "$ARMS" --table $k --tables 1316684 --seed $cards --first $((i * n)) --sessions $n --hands 300 --price 60 --threads 4 --out $f.part > $f.txt 2>&1
  mv $f.part $f.csv; echo "$(date -u +%T) $f" >> "$OUT/steps.txt"
done; done; echo "$(date -u +%T) all" >> "$OUT/steps.txt"
