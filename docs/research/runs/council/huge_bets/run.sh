#!/bin/bash
# PLAN.md: V1b at step 4's four tables with a diary, 120 sessions each. $0, four cores. What is there already isn't done again.
#   bash run.sh LAB PROGRAMS OUT      LAB and PROGRAMS as in ../reading/run.sh
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; mkdir -p "$O"; T=${THREADS:-4}
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
for from in 0 40 80; do for x in formula:TDR:1316676:1318538 amateur:GTD:1316676:1318539 learned:GR:1316676:1318541 folk:GTDR:1317848:1318540; do
  IFS=: read -r maker kinds players cards <<< "$x"; out="$O/huge-$maker-$(printf %03d $from)"; [ -s "$out.csv" ] && continue
  "$P/room" --file "$FILE" --table $maker --tables $players --seed $cards --first $from --sessions 40 --hands 300 --price 60 --threads "$T" \
    --arms "salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=$kinds&diary=4" --out "$out.part" --diary "$out.diary.csv" > "$out.txt" 2>&1 \
    && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $maker $from: $(head -1 "$out.txt")"
done; done
