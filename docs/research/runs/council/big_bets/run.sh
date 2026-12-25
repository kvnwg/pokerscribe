#!/bin/bash
# Step 3 of PLAN.md: what today's council (V0) and V1b win, move by move, at five kinds of weak table. $0, four cores. What is there already isn't done again.
#   bash run.sh LAB PROGRAMS OUT      LAB and PROGRAMS as in ../reading/run.sh
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; mkdir -p "$O"; T=${THREADS:-4}
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
for from in 0 40; do for x in formula:TDR:1316670:1318531 amateur:GTD:1316670:1318532 learned:GR:1316670:1318533 gut:GTDR:1316670:1318534 folk:GTDR:1317855:1318535; do
  IFS=: read -r maker kinds players cards <<< "$x"; out="$O/gain-$maker-$(printf %03d $from)"; [ -s "$out.csv" ] && continue
  "$P/room" --file "$FILE" --table $maker --tables $players --seed $cards --first $from --sessions 40 --hands 300 --price 60 --threads "$T" \
    --arms "salt=1&home=seat&pays=0.06&credit=7.5&kinds=$kinds,salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=$kinds" \
    --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $maker $from: $(head -1 "$out.txt")"
done; done
