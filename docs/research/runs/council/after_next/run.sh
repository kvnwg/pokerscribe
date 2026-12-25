#!/bin/bash
# The runs of PLAN.md. $0, four cores. What is there already isn't done again, so the same command goes on after a stop.
#   bash run.sh LAB PROGRAMS OUT STEP...     LAB holds k60/ and mwi-1.bps (the new lab file); PROGRAMS the examples room, warm, strike, gifts and lab
# Steps, in this order: strikes (what five open councils lose, for the prices), tables (the fresh weak tables), speed, and paper (the best trick at those prices) with
# TRICK="X1 X2", only the candidates that need it
# WHO="V1b X1": who strikes and tables are for. The order played: "V1b X1", then the tables of "V0 V1", then "X2". Each group's tables are files of their own, and
# read.py puts them together by session: the cards, the dice and the plain file are the same in all of them.
# PRACTICE=1: the practice seed and players, a small size, another folder. Never counted.
set -uo pipefail
L=${1:?}; X=${2:?}; O=${3:?}; shift 3; T=${THREADS:-4}; D=$(cd "$(dirname "$0")" && pwd)
F="$L/mwi-1.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"; C='salt=1&home=seat'
WARM=1318462 DEALS=1318463 COSTS=1318464 CALLS=1318465 HOLDS=1318466 CARDS=131847 PLAYERS=1316667 FOLK=1317852 SLOTS=${SLOTS:-16} PLAIN=40
SMALL=40 LARGE=4000 ACTED=60 CALLED=400 BLOCKS=${BLOCKS:-"0 40 80"} FOLKS=${FOLKS:-"0 40 80 120 160"} SESSIONS=40
[ -n "${PRACTICE:-}" ] && { WARM=1318480 DEALS=1318480 COSTS=1318480 CALLS=1318480 HOLDS=1318480 PLAYERS=1316610 FOLK=1317845 SLOTS=2 PLAIN=2 SMALL=8 LARGE=8 ACTED=2 CALLED=8 BLOCKS=0 FOLKS=0 SESSIONS=${PRACTICE}; }
mkdir -p "$O/strikes" "$O/paper" "$O/chips"; cd "$O" || exit 1
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
own() { case $1 in V1b) echo '&agree=off&bluffs=agree';; X1) echo '&agree=off&bluffs=agree&kinds=GTDRP';; X2) echo '&agree=off&bluffs=agree&kinds=GTDRP&pull=1:1:0.03';; esac; }
price() { python3 "$D/read.py" price "$O" "$1"; }
words() { case $1 in V0) echo "$C&pays=0.06&credit=7.5";; V1) echo "$C&pays=0.15&credit=7.5&agree=off&bluffs=off";; *) echo "$C&pays=$(price "$1")&credit=7.5$(own "$1")";; esac; }
warm() { # name, its words, who acts, seed, sessions, hands, more
  [ -s "$1.txt" ] && return
  "$X/warm" --file "$F" --council "$2" --weak "$3" --tables 1316627 --seed "$4" --sessions "$5" --hands "$6" --write "$5" --odds "$1.part" --threads "$T" "${@:7}" > "$1.log" 2>&1 < /dev/null && mv "$1.part" "$1.txt" && log "$1" || log "$1 FAILED: $(tail -c 200 "$1.log")"
}
room() { # table, seed, players, first session, arms
  local out; out=chips/$1-$(printf %03d "$4")-${WHO// /+}; [ -s "$out.csv" ] && return
  "$X/room" --file "$F" --table "$1" --tables "$3" --seed "$2" --first "$4" --sessions "$SESSIONS" --hands 300 --price 60 --threads "$T" --arms "$5" --out "$out.part" --moves "$out.moves.csv" > "$out.txt" 2>&1 \
    && mv "$out.part" "$out.csv" && log "$(head -1 "$out.txt")" || log "$out FAILED: $(tail -c 200 "$out.txt")"
}
WHO=${WHO:-"V1b X1"}; VERSIONS=$(for v in $WHO; do case $v in V1b | X1 | X2) echo -n "$v ";; esac; done)
priced() { for v in $VERSIONS; do [ -n "$(price $v)" ] || { log "no price for $v yet: strikes first"; exit 1; }; done; }
for step in "$@"; do case $step in
  strikes)
    "$X/strike" --file "$F" --council plain --settings fcpa6,trap6 --seed $DEALS --deals 300 --count $PLAIN --threads "$T" --to strikes/plain >> strikes.log 2>&1; log "plain files"
    for v in $VERSIONS; do # everybody acts weak at the price of 0.06, as in ../room_safety/step1.sh: what opens is the notes' matter
      warm "odds_$v" "$C&pays=0.06&credit=7.5$(own $v)" small:1 $WARM $SMALL 5,10,20,40 --out "notes_$v.txt"
      python3 "$D/read.py" slots "odds_$v.txt" 16 > "slots_$v.txt"
    done
    for ((slot = 0; slot < SLOTS; slot++)); do for v in $VERSIONS; do
      [ "$(ls strikes/"${v}"_{fcpa6,trap6}_"$slot"_*.csv 2> /dev/null | wc -l)" = 2 ] && continue
      "$X/strike" --file "$F" --council "$C&pays=0.06&credit=7.5$(own $v)" --notes "notes_$v.txt" --slots "slots_$v.txt" --settings fcpa6,trap6 --seed $DEALS --deals 300 --first "$slot" --count 1 --threads "$T" --to "strikes/$v" >> strikes.log 2>&1 \
        && log "slot $slot $v" || log "slot $slot $v FAILED: $(tail -c 200 strikes.log)"
    done; done ;;
  paper)
    priced
    [ -s paper/gave.csv ] || { "$X/gifts" --file "$F" --who limps:1,small:1,small:3,gives:6 --tables 1316627 --seed $COSTS --sessions $LARGE --hands 20 --price 100 --shown 400 --threads "$T" --out gave.part > gave.log 2>&1 && mv gave.part paper/gave.csv && log "what acting weak costs"; }
    for v in ${TRICK:-$VERSIONS}; do W=$(words $v)
      warm "paper/odds_calls-$v" "$W" calls $CALLS $CALLED 3,5,10 --out "paper/notes_calls-$v.txt" --chips "paper/chips_calls-$v.txt"
      for w in limps:1 small:1 small:3 gives:6; do warm "paper/odds_$v-${w//:/}" "$W" $w $HOLDS $ACTED 3,5,10,20 --out "paper/notes_$v.txt"; done
      rm -f paper/notes_*.txt
    done ;;
  tables)
    priced
    A=""; for v in $WHO; do A="$A${A:+ }$(words $v)"; done
    of() { # the letters that stay: every arm's words, those of X1 and X2 without the kinds that are left out
      local all="" a; for a in $A; do case $1:$a in
        gut:* | folk:*) ;;
        learned:*) a="${a/&kinds=GTDRP/}&kinds=GR" ;;
        *:*kinds=GTDRP*) a="${a/kinds=GTDRP/kinds=${2}P}" ;;
        *) a="$a&kinds=$2" ;;
      esac; all="$all${all:+,}$a"; done; echo "$all"; }
    seed() { [ -n "${PRACTICE:-}" ] && echo 1318480 || echo "$CARDS$1"; }
    for first in $FOLKS; do room folk "$(seed 5)" $FOLK "$first" "$(of folk)"; done
    for first in $BLOCKS; do
      room formula "$(seed 1)" $PLAYERS "$first" "$(of formula TDR)"; room amateur "$(seed 2)" $PLAYERS "$first" "$(of amateur GTD)"
      room learned "$(seed 3)" $PLAYERS "$first" "$(of learned GR)"; room gut "$(seed 4)" $PLAYERS "$first" "$(of gut)"
    done ;;
  speed) # one thread, nothing beside it, on the practice cards, all five versions
    VERSIONS="V1b X1 X2" priced
    [ -s speed.txt ] || { A=""; for v in V0 V1 V1b X1 X2; do A="$A${A:+,}$(words $v)"; done
      "$X/lab" --file "$F" --arms "$A" --table amateur --tables 1316610 --seed 1318480 --sessions 2 --hands 300 --price 0 --threads 1 > speed.part 2>&1 && mv speed.part speed.txt && log speed; } ;;
  *) echo "no step $step"; exit 1 ;;
esac; done
