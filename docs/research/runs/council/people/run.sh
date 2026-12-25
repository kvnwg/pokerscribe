#!/bin/bash
# The runs of PLAN.md. $0, four cores. What is there already isn't done again.
#   bash run.sh LAB PROGRAMS OUT STEP...     LAB holds k60/ and run1/strategy.bps (the room's lab file 1); PROGRAMS the examples bits and room
# Steps: first (without caution), deals (four times the deals for one kind alone), even (four kinds with the deals of five), caution (with it and the account), elsewhere (formula, amateur, learned without their related kind, and gut), bits
# Our own people are the letter P. net=folk lends the folk's: a ceiling, for measuring only.
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; shift 3; mkdir -p "$O/chips" "$O/bits"; T=${THREADS:-4}
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
C='salt=1&home=seat'; FREE="$C&margin=0&hedge=0&gate=off"
room() { # name, table, players, cards, first session, arms
  local out="$O/chips/$1-$2-$(printf %03d "$5")"; [ -s "$out.csv" ] && return
  "$P/room" --file "$FILE" --table "$2" --tables "$3" --seed "$4" --first "$5" --sessions "${SESSIONS:-40}" --hands 300 --price 60 --threads "$T" --arms "$6" \
    --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $1 $2 $5: $(head -1 "$out.txt")"
}
bits() { # name, maker, players, cards, more: our own people, and at the folk 200 others of the folk's maker
  local out="$O/bits/$1"; [ -e "$out/$2.done" ] && return
  "$P/bits" --file "$FILE" --people own --maker "$2" --tables "$3" --seed "$4" --sessions 24 --at 30,100,300 --threads "$T" --out "$out" "${@:5}" > "$out-$2.txt" 2>&1 \
    && touch "$out/$2.done" || echo "$(date -u +%T) bits $1 $2 FAILED"
  echo "$(date -u +%T) bits $1 $2: $(tail -1 "$out-$2.txt")"
}
A="see=truth&margin=0&hedge=0,$FREE&agree=off"
for net in "" "&net=folk"; do A="$A,$FREE&agree=off&kinds=P$net,$FREE&agree=off&kinds=GTDRP$net,$FREE&agree=off&kinds=GTDRP&voice=0.5$net"; done
B="$C&pays=0.06&credit=7.5"
for pays in 0.06 0.24; do X="$C&pays=$pays&credit=7.5&agree=off"
  B="$B,$X"; for net in "" "&net=folk"; do B="$B,$X&kinds=GTDRP$net,$X&kinds=GTDRP&voice=0.5$net"; done
done
for step in "$@"; do case $step in
  first) for first in 0 40; do room first folk 1317846 1317991 $first "$A"; done ;;
  deals) D="see=truth&margin=0&hedge=0"; for first in 80 120; do room deals folk 1317846 1317991 $first \
      "$D,$D&deals=4,$FREE&agree=off,$FREE&agree=off&kinds=P&deals=4,$FREE&agree=off&kinds=P&net=folk&deals=4"; done ;;
  caution) for first in 0 40; do room caution folk 1317846 1317991 $first "$B"; done ;;
  even) for first in 0 40; do room even folk 1317846 1317991 $first "$C&pays=0.06&credit=7.5&agree=off&deals=1.25"; done ;; # needs the later build of room
  elsewhere) for first in 0 40; do
      for a in formula:TDR:1317992 amateur:GTD:1317993 learned:GR:1317994 gut:GTDR:1317995; do IFS=: read -r kind letters cards <<< "$a"
        X="$C&pays=0.06&credit=7.5&agree=off&kinds=$letters"
        room elsewhere $kind 1316659 $cards $first "$X,${X}P,${X}P&voice=0.5,${X}P&net=folk"; done; done ;;
  tables) X="$C&pays=0.06&credit=7.5" # the tables and cards of `folk play --seed 1317844`; VOICE="&voice=0.5" if that was chosen
    for ((first = ${FROM:-0}; first < ${TO:-600}; first += 40)); do room tables folk 1317844 1317844 $first "$X&agree=off,$X&agree=off&kinds=GTDRP${VOICE:-}"; done ;;
  bits) bits own folk 1317847 1317988; for m in formula amateur learned; do bits own $m 1316652 1317989; done ;;
  bits400) bits own400 folk 1317847 1317988 --count 400 ;;
  *) echo "no step $step"; exit 1 ;;
esac; done
