#!/bin/bash
# The steps of PLAN.md. $0, four cores. What is there already isn't done again.
#   WRONG=DIR bash run.sh LAB PROGRAMS OUT STEP...     LAB and PROGRAMS as in ../reading/run.sh; WRONG: the players with a wrong goal, by ../kinds/train.sh
# Steps: bits (what picks the form), gut (the blind kind, in bits), and with SAY='between=X&keep=X', the picked form: guard, chips, old (the average of the old kinds beside them)
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; shift 3; mkdir -p "$O"; T=${THREADS:-4}
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
C='salt=1&home=seat&agree=off&bluffs=agree'; ACCOUNT='&pays=0.15&credit=7.5'
kinds() { case $1 in formula) echo TDRPW ;; amateur) echo GTDPW ;; learned) echo GRW ;; folk | gut) echo GTDRPW ;; G) echo TDRPW ;; R) echo GTDPW ;; T | D) echo GRW ;; esac; }
old() { kinds $1 | tr -d PW; }
bits() { # maker, players, cards
  [ -e "$O/bits/$1.done" ] && return; mkdir -p "$O/bits"
  "$P/bits" --file "$FILE" --maker $1 --tables $2 --seed $3 --sessions 40 --threads "$T" --out "$O/bits" --at 0,15,60,200 --people own --wrong "${WRONG:?}" \
    --play "$C&kinds=$(kinds $1)&wrong=$WRONG" > "$O/bits-$1.txt" 2>&1 && touch "$O/bits/$1.done" || echo "$(date -u +%T) bits $1 FAILED"
  echo "$(date -u +%T) bits $1: $(tail -1 "$O/bits-$1.txt")"
}
room() { # name, maker, players, cards, first session, sessions, arms
  local out="$O/$1-$2-$(printf %03d "$5")"; [ -s "$out.csv" ] && return
  "$P/room" --file "$FILE" --table $2 --tables $3 --seed $4 --first $5 --sessions $6 --hands 300 --price 60 --threads "$T" --arms "$7" \
    --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $1 $2 $5: $(head -1 "$out.txt")"
}
two() { local a="$C$ACCOUNT&kinds=$(kinds $1)&wrong=${WRONG:?}"; echo "$a,$a&${SAY:?}"; }
cards() { case $1 in formula) echo 1318531 ;; amateur) echo 1318532 ;; learned) echo 1318533 ;; gut) echo 1318534 ;; folk) echo 1318535 ;; esac; }
players() { [ $1 = folk ] && echo 1317855 || echo 1316670; }
for step in "$@"; do case $step in
  bits) for m in formula amateur learned; do bits $m 1316693 1318522; done; bits folk 1317847 1318522 ;;
  gut) bits gut 1316655 1318523 ;;
  guard) for m in G T D R; do room guard $m 1318525 1318526 0 40 "$(two $m)"; done ;;
  chips) for from in 0 40 80 120 160; do for m in formula amateur learned gut folk; do room chips $m $(players $m) $(cards $m) $from 40 "$(two $m)"; done; done ;;
  old) for from in 0 40 80 120 160; do for m in formula amateur learned gut folk; do
      k=$(old $m); all=$(kinds $m); room old $m $(players $m) $(cards $m) $from 40 "$C$ACCOUNT&kinds=$k&deals=$(python3 -c "print(round(${#all} / ${#k}, 7))")"
    done; done ;;
  *) echo "no step $step"; exit 1 ;;
esac; done
