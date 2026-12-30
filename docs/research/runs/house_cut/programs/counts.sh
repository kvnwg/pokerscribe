#!/bin/bash
# All five counts of ../README.md, one after the other, as soon as the six files are there. Start it again after a stop: it goes on where it was. $0.
#   L=folder of train.sh BIN=folder of exam OUT=folder bash counts.sh
set -uo pipefail
cd "$(dirname "$0")"; export L BIN OUT
until [ "$(ls "$L"/{plain,cut,scut,splain,plain2,cut2}.bps 2>/dev/null | wc -l)" = 6 ]; do sleep 20; done
while pgrep -x blueprint > /dev/null; do sleep 5; done
say() { echo "$(date -u +%FT%TZ) $*"; }
for x in "scut 24000 24 strong:scut 1321191" "splain 24000 24 strong:splain 1321192" "formula 8000 8 formula 1321193" "amateur 8000 8 amateur 1321193" "learned 8000 8 learned 1321193"; do
  read -r row n parts table stream <<< "$x"; say "count $row"
  for try in 1 2 3; do bash play.sh "$row" "$n" "$parts" "$table" "$stream" plain cut plain2 cut2; [ "$(ls "$OUT/$row"-[0-9][0-9][0-9].json 2>/dev/null | wc -l)" = "$parts" ] && break; done
done
say "ALL COUNTS PLAYED"
