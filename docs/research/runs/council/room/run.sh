#!/bin/bash
# The counted sessions of PLAN.md, in blocks of 40 sessions a table. $0, four cores. A block that is there already isn't played again.
#   bash run.sh LAB ROOM     LAB holds k60/, run1/strategy.bps and run2/strategy.bps; ROOM is the program examples/room
# A file named STOP-5 in LAB ends it after the block that is being played.
set -uo pipefail
L=${1:?}; ROOM=${2:?}; O="$L/rows"; mkdir -p "$O/1" "$O/2"
C='salt=1&home=seat'; ONE='margin=0&hedge=0'
CHEAP="see=truth&$ONE,see=truth&margin=1&hedge=0.3"
STEPS="see=maker&$ONE,$C&agree=off&$ONE&gate=off,$C&$ONE&gate=off,$C&hedge=0&gate=off,$C&gate=off,$C,$C&pays=0.06&credit=7.5,see=truth&$ONE&deals=8,$C&pool=on&deals=4"
LOOSE="see=truth&$ONE,see=maker&$ONE,$C&agree=off&$ONE&gate=off,$C,$C&pays=0.06&credit=7.5,$C&agree=off,$C&pays=0.06&credit=7.5&agree=off"
SECOND="$C&pays=0.06&credit=7.5,$C&pays=0.06&credit=7.5&agree=off"
POTS="$C&pays=0.06&credit=7.5&pool=on&deals=4,$C&pool=on,$C&$ONE&gate=off&pool=on&deals=4"
GUT="$C,$C&pays=0.06&credit=7.5,$C&pool=on&deals=4,$C&pays=0.06&credit=7.5&pool=on&deals=4"
MEAN="$C&agree=off,$C&pays=0.06&credit=7.5&agree=off"
ACCOUNT="&pays=0.06&credit=7.5"
block() { # file 1 or 2, name of the arms, arms, kind, tables, cards, first session
  local out="$O/$1/$4-$2-$(printf %03d "$7")"; [ -s "$out.csv" ] && return
  [ -e "$L/STOP-5" ] && { echo "$(date -u +%T) stopped before $out"; exit 0; }
  until [ -s "$L/run$1/strategy.bps" ] && [ -e "$L/lean$1.ok" ]; do sleep 5; done
  "$ROOM" --file "$L/run$1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1" --arms "$3" --table "$4" --tables "$5" --seed "$6" --first "$7" \
    --sessions 40 --hands 300 --price 60 --threads 4 --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $1 $2 $4 $7: $(head -1 "$out.txt")"
}
related() { # from, to, name, the change: without the kinds of model that come from the players' own workshop
  local first a arms; for ((first = $1; first < $2; first += 40)); do
    for a in formula:TDR:1317731 amateur:GTD:1317732 learned:GR:1317733; do IFS=: read -r kind letters cards <<< "$a"
      arms="$C&kinds=$letters$4"; [ "$3" = related ] && arms="$C&kinds=$letters,$arms"
      [ "$3" = account ] && arms="$C&kinds=$letters$4,$C&kinds=$letters$4&pool=on&deals=4,$C&kinds=$letters$4&agree=off"
      block 1 "$3" "$arms" "$kind" 1316608 "$cards" "$first"; done
  done
}
kinds() { # file, name, arms, from, to
  local first; for ((first = $4; first < $5; first += 40)); do
    block "$1" "$2" "$3" formula 1316608 1317731 "$first"; block "$1" "$2" "$3" amateur 1316608 1317732 "$first"; block "$1" "$2" "$3" learned 1316608 1317733 "$first"
  done
}
# The order was changed five times on 25 December (PLAN.md, "Changed on the way" and below it, 00:58, 01:15, 01:22, 01:56 and 03:00 UTC): the first lines were there already.
kinds 1 truth "$CHEAP" 0 160
kinds 1 pots "$POTS" 0 40
related 0 40 related "&pool=on&deals=4"
for first in 0 40; do block 1 gut "$GUT" gut 1316655 1317735 $first; done
kinds 1 mean "$MEAN" 0 40
related 0 40 meanrelated "&agree=off"
for first in 0 40; do block 1 gutmean "$MEAN" gut 1316655 1317735 $first; done
related 0 40 account "$ACCOUNT"
until [ -s "$L/winner" ]; do sleep 2; done      # the change that won by the rule of 01:56 UTC, as it is written in a council's words
for first in 0 40 80 120; do
  for a in formula:TDR:1317736 amateur:GTD:1317737 learned:GR:1317738; do IFS=: read -r kind letters cards <<< "$a"
    W="$C&kinds=$letters&pays=0.06&credit=7.5"; block 1 confirm "$W,$W$(cat "$L/winner")" "$kind" 1316609 "$cards" "$first"; done
done
kinds 2 truth "$CHEAP" 0 160
kinds 2 second "$SECOND" 0 40
for first in 0 40; do block 1 loose "$LOOSE" loose 1316654 1317734 $first; done
echo "$(date -u +%T) all played"
