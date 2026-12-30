#!/bin/bash
# The hands of README.md's step 1. $0, offline. What is there isn't done again.
#   bash data.sh OUT LAB BITS train|choose|count
# OUT/STEP gets the learner's tables; choose and count also get OUT/STEP/told, what the council's own models said of the same sessions (../reading/bits.py reads it).
set -uo pipefail
O=${1:?}; LAB=${2:?}; B=${3:?}; what=${4:?}; T=${THREADS:-4}
F="$LAB/five-time.bps?tables=$LAB/k60&read=never-all-in+near-all-in+tiny-first&map=1"
# the made-up players, the cards, the folk's and gut's tuning seeds, sessions
case $what in
  train) own=1321381 cards=1321384 folk=1317846 gut=1316690 N=${N:-120} how=cards ;;
  choose) own=1321382 cards=1321385 folk=1317847 gut=1316691 N=${N:-24} how=table ;;
  count) own=1321383 cards=1321386 folk=1317848 gut=1316692 N=${N:-40} how=table ;;
esac
D=$O/$what; mkdir -p "$D"
one() { # maker, its players, the first session, sessions, more words
  local maker=$1 players=$2 first=$3 n=$4 out=$5; shift 5
  [ -e "$out/$maker.done" ] && return; mkdir -p "$out"
  "$B" --file "$F" --maker "$maker" --tables "$players" --first "$first" --sessions "$n" --seed $cards --threads $T "$@" --out "$out" && touch "$out/$maker.done" || echo "$out $maker FAILED"
}
for m in G T D R; do one $m $own 0 $N "$D" --answers $how; done
one folk $folk 70000 $N "$D" --answers $how; one gut $gut 70000 $N "$D" --answers $how
[ $what = train ] && { one wide 1321387 0 $((N * 4)) "$D" --answers cards; exit; }
for m in G T D R; do one $m $own 0 $N "$D/told" --at 10,30,100,300 --fit 1:1:0.03; done
one folk $folk 70000 $N "$D/told" --at 10,30,100,300 --fit 1:1:0.03; one gut $gut 70000 $N "$D/told" --at 10,30,100,300 --fit 1:1:0.03
