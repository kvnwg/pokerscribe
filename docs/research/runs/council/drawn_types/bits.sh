#!/bin/bash
# bits.sh BIN FILE CARDS OUT practice|counted|mixed|try: step 2 of README.md on 4 cores. The plain file sits with five of each kind; today's types, the drawn ones (letter a) and the doubles of the smooth crowd (b) are
# asked about the same moves. mixed: the middle way of the page in the drawn ones' place (seed 1,322,112, players from 302,000 on). practice: seed 1,322,103, players from session 300,000 on. counted: seed 1,322,104, players from 301,000 on. try: tiny, seed 1,322,119, never counted.
set -uo pipefail; SETS=types,small
B=${1:?}; F="${2:?}?tables=${3:?}&map=1"; O=${4:?}/${5:?}; mkdir -p "$O"
case $5 in
  practice) SEED=1322103 FIRST=300000 SESSIONS=24;;
  counted) SEED=1322104 FIRST=301000 SESSIONS=120;;
  mixed) SEED=1322112 FIRST=302000 SESSIONS=120 SETS=mixed,small;;
  try) SEED=1322119 FIRST=309000 SESSIONS=2;;
  *) echo "practice, counted, mixed or try"; exit 1;;
esac
for t in formula amateur learned folk gut; do people=1316671; [ $t = folk ] && people=1317859
  [ -s "$O/$t.done" ] || { "$B/bits" --file "$F" --maker $t --tables $people --first $FIRST --seed $SEED --sessions $SESSIONS --at 0,30,100,300 --doubles $SETS --out "$O" > "$O/$t.txt" 2>&1 && echo done > "$O/$t.done" || { tail -3 "$O/$t.txt"; exit 1; }; }
  echo "$(date -u +%T) $t"
done
