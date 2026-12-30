#!/bin/bash
# bits.sh BIN FILE CARDS OUT practice|counted|try [SHAPE]: step 2 of README.md on 4 cores. The plain file sits with five of each kind; the rows' doubles and the smooth ones are asked about the same moves.
# practice: both shapes (seed 1,321,587, players from session 200,000 on). counted: one SHAPE and its three other crowds (seed 1,321,588, players from 201,000 on). try: tiny, seed 1,321,618, never counted.
set -uo pipefail
B=${1:?}; F="${2:?}?tables=${3:?}&map=1"; O=${4:?}/${5:?}; mkdir -p "$O"
case $5 in
  practice) SEED=1321587 FIRST=200000 SESSIONS=40 SETS=large,small;;
  counted) SEED=1321588 FIRST=201000 SESSIONS=120 SETS="${6:?the shape that practice chose},$6:1,$6:2,$6:3";;
  try) SEED=1321618 FIRST=209000 SESSIONS=2 SETS=large,small;;
  *) echo "practice, counted or try"; exit 1;;
esac
echo "$SETS" > "$O/sets"
for t in formula amateur learned folk gut; do people=1316671 first=$FIRST; [ $t = folk ] && people=1317859 first=$((FIRST - 20000))
  [ -s "$O/$t.done" ] || { "$B/bits" --file "$F" --maker $t --tables $people --first $first --seed $SEED --sessions $SESSIONS --at 0,30,100,300 --doubles "$SETS" --out "$O" > "$O/$t.txt" 2>&1 && echo done > "$O/$t.done" || { tail -3 "$O/$t.txt"; exit 1; }; }
  echo "$(date -u +%T) $t"
done
