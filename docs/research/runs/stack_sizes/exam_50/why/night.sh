#!/bin/bash
# Step 4, in blocks of 20 sessions of 300 hands. A block that is there isn't played again; nothing is read here.
cd /root/why50/step4; export BIN=/root/why50/step4/two_books; mkdir -p rows
block() { # BOT WAY FIRST DEALS
  local f=rows/$1-$2-$3.txt; [ -s "$f" ] && return; bash go.sh $1 formula $3 20 300 $4 4 "$f.part" $2 2>> night.err && [ "$(grep -c ^whole "$f.part")" = 20 ] && mv "$f.part" "$f" || { echo "STOPPED at $f" >> night.err; exit 1; }
  echo "$(date -u +%H:%M) $f" >> night.log; }
for s in $(seq 500000 20 500100); do block dice old $s 100; done
for s in $(seq 500000 20 500280); do block B old $s 100; block B new $s 100; done
for s in $(seq 510000 20 510220); do block next old $s 64; done
echo "$(date -u +%H:%M) ALL" >> night.log
