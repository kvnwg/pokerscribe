#!/bin/bash
# Steps 1 and 2 of README.md. $0, four cores. What is there already isn't done again.
#   bash run.sh LAB PROGRAMS OUT STEP...     as in ../reading/run.sh; step 1: first (what decides), beside, learned, gut
# step 2, with WRONG=DIR, the folder of train.sh: wbits, decide (what decides), account, all (every kind, with W and without)
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; shift 3; mkdir -p "$O"; T=${THREADS:-4}
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
C='salt=1&home=seat&agree=off'; ACCOUNT='&pays=0.06&credit=7.5'
room() { # kind, players, cards, first session, sessions, name, arms
  local out="$O/$6-$1-$(printf %03d "$4")"; [ -s "$out.csv" ] && return
  "$P/room" --file "$FILE" --table "$1" --tables "$2" --seed "$3" --first "$4" --sessions "$5" --hands 300 --price 60 --threads "$T" --arms "$7" \
    --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $6 $1 $4: $(head -1 "$out.txt")"
}
arms() { # words, kinds...
  local w=$1 a="" k; shift; for k in "$@"; do a="$a,$C$w&kinds=$k"; done; echo "$a"
}
cards() { case $1 in formula) echo 1317901 ;; amateur) echo 1317902 ;; learned) echo 1317903 ;; esac; }
fresh() { case $1 in formula) echo 1318157 ;; amateur) echo 1318158 ;; learned) echo 1318159 ;; esac; } # step 2
singles() { case $1 in formula) echo T D R ;; amateur) echo G T D ;; learned) echo G R ;; esac; }
pairs() { case $1 in formula) echo TD TR DR ;; amateur) echo GT GD TD ;; esac; }
strangers() { case $1 in formula) echo TDR ;; amateur) echo GTD ;; learned) echo GR ;; esac; }
three() { case $1 in formula) echo TDR ;; amateur) echo GTD ;; esac; }
for step in "$@"; do case $step in
  first) for k in formula amateur; do
      a="$(arms "&deals=1.5" $(pairs $k))"; b="$(arms "" $(three $k))"
      room $k 1316694 $(cards $k) 40 80 equal "${a#,}$b"; room $k 1316694 $(cards $k) 0 40 equal "${a#,}"; room $k 1316694 $(cards $k) 120 80 equal "${a#,}"
    done ;;
  beside) for k in formula amateur; do a="$(arms "" $(singles $k) $(pairs $k))$(arms "$ACCOUNT" $(singles $k) $(pairs $k))"
      for from in "0 40" "120 80"; do room $k 1316694 $(cards $k) $from usual "${a#,}"; done
    done ;;
  learned) a="$(arms "" G R)$(arms "&deals=2" G R)$(arms "$ACCOUNT" G R)"
    for from in "0 40" "120 80"; do room learned 1316694 1317903 $from usual "${a#,}"; done ;;
  gut) a="$(arms "&deals=1.3333333" GTD GTR GDR TDR)"; room gut 1316655 1317735 0 80 equal "${a#,}" ;;
  wbits) for k in formula amateur learned; do
      mkdir -p "$O/wbits"; [ -e "$O/wbits/$k.done" ] && continue
      "$P/bits" --file "$FILE" --maker $k --tables 1316693 --seed 1318156 --sessions 24 --threads "$T" --out "$O/wbits" --at 30,300 --wrong "${WRONG:?}" \
        --play "$C&margin=0&hedge=0&gate=off&kinds=$(strangers $k)" > "$O/wbits-$k.txt" 2>&1 && touch "$O/wbits/$k.done" || echo "$(date -u +%T) wbits $k FAILED"
      echo "$(date -u +%T) wbits $k: $(tail -1 "$O/wbits-$k.txt")"
    done ;;
  decide | account | all) for from in "200 80" "280 80" "360 80" "440 80" "520 80"; do for k in formula amateur learned; do
      o=$(strangers $k); w=""; [ $step != decide ] && [ ${from% *} -ge 360 ] && continue # what stands beside it: 160 sessions
      [ $step = account ] && w=$ACCOUNT; [ $step = all ] && o=GTDR
      n=${#o}; d=$(python3 -c "print(round(($n + 1) / $n, 7))"); W="&wrong=${WRONG:?}"
      a="$C$w&kinds=$o&deals=$d,$C$w&kinds=${o}W$W"; [ $step = all ] && a="$a,$C$ACCOUNT&kinds=$o&deals=$d,$C$ACCOUNT&kinds=${o}W$W"
      room $k 1316694 $(fresh $k) $from "w-$step" "$a"
    done; done ;;
  *) echo "no step $step"; exit 1 ;;
esac; done
