#!/bin/bash
# Step 4 of PLAN.md, its one run in chips: V1b, and V1b whose models fold to big bets more often than they say, on the same cards. $0, four cores. What is there already isn't done again.
#   SHY=WORDS bash chips.sh LAB PROGRAMS OUT      WORDS: what `read.py learned` says; LAB and PROGRAMS as in ../reading/run.sh
#   WHICH=beside: the tables that were played after the stop, beside it (the plan's last part).
# To try the way itself first: CARDS=1318521 SESSIONS=2 COUNT=1, into another directory.
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; mkdir -p "$O"; T=${THREADS:-4}; n=${SESSIONS:-40}; : "${SHY:?}"
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
TABLES="chips:formula:TDR:1316676:1318538 chips:amateur:GTD:1316676:1318539 chips:folk:GTDR:1317848:1318540"
[ "${WHICH:-rule}" = beside ] && TABLES="chips:learned:GR:1316676:1318541 all:learned:GTDR:1316676:1318541 all:formula:GTDR:1316676:1318538 all:amateur:GTDR:1316676:1318539"
for i in $(seq 0 $((${COUNT:-3} - 1))); do for x in $TABLES; do
  IFS=: read -r name maker kinds players cards <<< "$x"; from=$((i * n)); out="$O/$name-$maker-$(printf %03d $from)"; [ -s "$out.csv" ] && continue
  arm="salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=$kinds"
  "$P/room" --file "$FILE" --table $maker --tables $players --seed ${CARDS:-$cards} --first $from --sessions $n --hands 300 --price 60 --threads "$T" \
    --arms "$arm,$arm&shy=$SHY" --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $name $maker $from: $(head -1 "$out.txt")"
done; done
