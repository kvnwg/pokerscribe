#!/bin/bash
# The tables of ../ON_B.md. $0, 4 threads. The lab build: this branch's engine with lab.diff, never pushed as code.
#   FOLK=/lab/build/folk FILE=/path/B.byline TABLES=/path/buckets-200 OUT=/a/folder bash run.sh
# Parts of 200 sessions; a part whose result is there is skipped, so the same command goes on. After three parts read.py makes THE reading.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"
F="plcp:$FILE?tables=$TABLES"; C="council:$F&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat"
A="$F,$C&pays=0.06&credit=7.5,$C&pays=0.24&credit=7.5&agree=off,$C&pays=0.06&credit=7.5&agree=off"
for first in 0 200 400 600 800; do
  f=$OUT/part-$first.jsonl
  [ -s "$f" ] || { "$FOLK" play --agent "$A" --seed 1317844 --first $first --sessions 200 --hands 300 --threads 4 > "$f.part"; mv "$f.part" "$f"; }
  echo "$(date -u +%FT%TZ) part $first" >> "$OUT/steps.txt"
  if [ $first = 400 ]; then python3 -I "$HERE/read.py" "$OUT" 0 600 > "$OUT/reading.txt"; fi
done
python3 -I "$HERE/read.py" "$OUT" 600 1000 > "$OUT/reading-rest.txt"
python3 -I "$HERE/read.py" "$OUT" 0 1000 > "$OUT/reading-all.txt"
