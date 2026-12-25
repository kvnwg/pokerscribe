#!/bin/bash
# The runs of PLAN.md. $0, four cores. What is there already isn't done again.
#   bash run.sh LAB PROGRAMS OUT STEP...     LAB holds k60/ and run1/strategy.bps; PROGRAMS the examples bits and room
# Steps: known (bits of the known ones), order (their chips), practice (our own players, for learning), check (others, for checking),
# own and owncheck (the same players in chips, always without the related kind), candidates (bits of the fixed candidates), played and final
# (bits in sessions that the council plays), chips and fresh (the table; ARMS="a,b,..." in a council's words, NAME=the name of the block, AWAY=1 without the related kind), gut (one reading at the blind kind)
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; shift 3; mkdir -p "$O"; T=${THREADS:-4}
FILE="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
C='salt=1&home=seat'; ONE='margin=0&hedge=0'; FREE="$C&$ONE&gate=off"
bits() { # folder, maker, players, cards, sessions, more
  [ -e "$O/$1/$2.done" ] && return
  "$P/bits" --file "$FILE" --maker "$2" --tables "$3" --seed "$4" --sessions "$5" --threads "$T" --out "$O/$1" "${@:6}" > "$O/$1-$2.txt" 2>&1 && touch "$O/$1/$2.done" || echo "$(date -u +%T) $1 $2 FAILED"
  echo "$(date -u +%T) $1 $2: $(tail -1 "$O/$1-$2.txt")"
}
room() { # name, kind, players, cards, first session, sessions, arms
  local out="$O/chips/$1-$2-$(printf %03d "$5")"; mkdir -p "$O/chips"; [ -s "$out.csv" ] && return
  "$P/room" --file "$FILE" --table "$2" --tables "$3" --seed "$4" --first "$5" --sessions "$6" --hands 300 --price 60 --threads "$T" --arms "$7" \
    --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 && mv "$out.part" "$out.csv" || echo "$(date -u +%T) $out FAILED"
  echo "$(date -u +%T) $1 $2 $5: $(head -1 "$out.txt")"
}
away() { case $1 in formula | G) echo TDR ;; amateur | R) echo GTD ;; *) echo GR ;; esac; }
table() { # name, players, cards of each kind, first, sessions, kinds
  local k=0 kind arms a; local cards=(${3//,/ })
  for kind in ${6:-formula amateur learned}; do
    arms=""; IFS=, read -ra all <<< "$ARMS"
    for a in "${all[@]}"; do arms="$arms,$C&$a"; [ -n "${AWAY:-}" ] && arms="$arms&kinds=$(away $kind)"; done
    room "$1" $kind "$2" "${cards[$k]}" "$4" "$5" "${arms#,}"; k=$((k + 1))
  done
}
for step in "$@"; do case $step in
  known) for m in formula amateur learned; do bits known $m 1316608 1317882 40; done ;;
  order) # the known ones, the control of PLAN.md, and each kind alone
    A="see=truth&$ONE,see=maker&$ONE,$FREE&agree=off,$FREE&pool=on&deals=4,$FREE&pool=on&deals=4&between=0"; for k in G T D R; do A="$A,$FREE&kinds=$k"; done
    room order formula 1316608 1317731 0 40 "$A"; room order amateur 1316608 1317732 0 40 "$A"; room order learned 1316608 1317733 0 40 "$A" ;;
  practice) for m in G T D R; do bits practice $m 1317891 1317892 "${SESSIONS:-20}" --at 30,100,300 --fit "${PULLS:?}"; done ;;
  check) for m in G T D R; do bits check $m 1317893 1317894 "${SESSIONS:-20}" --at 30,100,300 --fit "${PULLS:?}"; done ;;
  candidates) for m in formula amateur learned; do bits candidates $m 1316693 1317883 40 --fit "${PULLS:?}"; done ;;
  played) # the second round's measure: bits in sessions that the average plays, the related kind away
    for m in G:1317891 T:1317891 D:1317891 R:1317891 formula:1316608 amateur:1316608 learned:1316608; do
      bits played ${m%:*} ${m#*:} 1317881 24 --at 30,300 --fit "${PULLS:?}" --play "$FREE&agree=off&kinds=$(away ${m%:*})"; done ;;
  final) # the same for the candidate at fresh sessions of the exam's players, without the related kind (AWAY=1) and with all four
    for m in formula amateur learned; do k=GTDR; [ -n "${AWAY:-}" ] && k=$(away $m)
      bits final-$k $m 1316693 1317883 24 --at 30,300 --fit "${PULLS:?}" --play "$FREE&agree=off&kinds=$k"; done ;;
  own) AWAY=1 table "${NAME:?}" 1317891 1317904,1317905,1317906,1317907 0 "${SESSIONS:-40}" "G T D R" ;;
  owncheck) AWAY=1 table "${NAME:?}" 1317893 1317908,1317909,1317910,1317911 0 "${SESSIONS:-40}" "G T D R" ;;
  chips) table "${NAME:?}" 1316608 1317731,1317732,1317733 0 40 ;;
  fresh) table "${NAME:?}" 1316694 1317901,1317902,1317903 "${FIRST:-0}" "${SESSIONS:-40}" ;; # FIRST=40 and FIRST=120 with SESSIONS=80: the repeats
  gut) room gut gut 1316655 1317735 0 80 "$C&agree=off,$C&agree=off&pull=1:1:0.03,$C&agree=off&pays=0.06&credit=7.5,$C&agree=off&pays=0.06&credit=7.5&pull=1:1:0.03" ;; # one reading, the candidate fixed
  *) echo "no step $step"; exit 1 ;;
esac; done
