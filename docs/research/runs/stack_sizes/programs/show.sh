#!/bin/bash
# Writes ../results/counts.txt from the rows that are complete: OUT=folder of count.sh bash show.sh
cd "$(dirname "$0")"; R="python3 read.py ${OUT:?}"; {
for n in 100:o100,o100b 50:o50,o100,pre 200:o200,o100,pre 75:o75,o100,o50 150:o150,o100,o200 long:o200long,o200,o100 mix:near,o100; do D=${n%%:*}; A=${n#*:}
  [ "$(ls "$OUT"/learned-"$D"-*.json 2>/dev/null | wc -l)" = 12 ] && $R "strong-$D=$A" "formula-$D=$A" "amateur-$D=$A" "learned-$D=$A" "weak-$D=$A"
done; } > ../results/counts.txt; cat ../results/counts.txt | grep -E "sessions|minus"
