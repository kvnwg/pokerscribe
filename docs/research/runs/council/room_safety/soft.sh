#!/bin/bash
# The search for a safe version (README.md, "A safe version"), in three stages. The same command goes on after a stop.
#   FILE=mwi.bps TABLES=k60 OUT=folder BIN=target/release bash soft.sh strikes      the softer councils: the same strikes as step 1
#   ... bash soft.sh paper                                                          what acting weak costs and what the accounts hold after it, at every price
#   ... bash soft.sh costs                                                          what acting weak costs, once more on fresh cards with 20 times the sessions
#   ... WHO=today WORDS='salt=1&...' bash soft.sh caller                               somebody pays by calling everything: what that costs among five of them, what they then win
#   ... bash soft.sh second                                                         the second round's strikes, only when the weak tables are read
#   ... BLOCKS="0 40" bash soft.sh weak                                             what every version wins at the weak tables, on the same cards
#   ... bash soft.sh seven                                                          the same for today's council at 0.07, fixed later
# OUT is step 1's folder: its notes, sessions and plain strikes are used again.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; cd "${OUT:?}"; mkdir -p strikes paper weak; X="${BIN:?}/examples"
F="${NAME:-${FILE:-}?tables=${TABLES:-}&read=never-all-in+near-all-in&map=1}"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
run() { # its file, command
  local f=$1; shift; [ -s "$f" ] && return
  "$@" --threads $T --out "$f.part" > "$f.log" 2>&1 && mv "$f.part" "$f" && log "$f" || log "$f FAILED: $(tail -c 200 "$f.log")"
}
versions() { python3 "$D/read.py" versions "$OUT"; }      # its key, a tab, its words: the prices come from the strikes
case "${1:?}" in
strikes|second)
  list=("margin &margin=2" "nobluff &bluffs=off" "nobluffold &bluffs=off&folds=off")
  [ $1 = second ] && list=("nocall &bluffs=off&calls=off" "both &bluffs=off&calls=off&weak=0.75" "thin &bluffs=off&weak=0.75" "nobluff &bluffs=off")
  for who in "${list[@]}"; do n=${who%% *}; for slot in $([ $1$n = secondnobluff ] && seq 8 15 || seq 0 7); do
    ls strikes/${n}_trap6_${slot}_*.csv > /dev/null 2>&1 && continue
    "$X/strike" --file "$F" --council "salt=1&home=seat&pays=0.06&credit=7.5&agree=off${who#* }" --notes notes_small1.txt --slots slots_small1.txt --settings fcpa6,trap6 --seed 1317942 \
      --deals 300 --first $slot --count 1 --threads $T --to strikes/$n >> strikes.log 2>&1; log "slot $slot $n"
  done; done;;
paper)
  run paper/acts_gave.csv "$X/gifts" --file "$F" --who limps:1,small:1,small:3,gives:6,stays,calls --tables 1316627 --seed 1317941 --sessions 200 --hands 20 --price 100 --shown 400
  versions | grep -v -e rich= -e ^average.*pays=0.06 -e ^todaysafe | while IFS=$'\t' read -r key words; do n=calls-$key      # not for the one that isn't safe anyway, nor for today's twice
    run paper/notes_$n.txt "$X/warm" --file "$F" --council "$words" --weak calls --tables 1316627 --seed 1317947 --sessions 400 --hands 3,5,10 --write 16 --odds paper/odds_$n.txt --chips paper/chips_$n.txt < /dev/null
  done
  { versions; echo pays=0.07; } | grep -v rich= | grep -o 'pays=[0-9.]*' | sort -u | while IFS== read -r _ price; do for w in limps:1 small:1 small:3 gives:6; do n=${w//:/}
    run paper/notes_${price}_$n.txt "$X/warm" --file "$F" --council "salt=1&home=seat&pays=$price&credit=7.5&agree=off" --weak $w --tables 1316627 --seed 1317941 --sessions 60 --hands 3,5,10,20 --write 1 --odds paper/odds_${price}_$n.txt < /dev/null
  done; done;;
costs)
  run paper/acts_gave_more.csv "$X/gifts" --file "$F" --who limps:1,small:1,small:3,gives:6 --tables 1316627 --seed 1317957 --sessions 4000 --hands 20 --price 100 --shown 400;;
caller)
  n=calls-${WHO:?}
  run paper/notes_$n.txt "$X/warm" --file "$F" --council "${WORDS:?}" --weak calls --tables 1316627 --seed 1317947 --sessions 400 --hands 3,5,10 --write 16 --odds paper/odds_$n.txt --chips paper/chips_$n.txt
  python3 "$D/read.py" open10 paper/odds_$n.txt > slots_$n.txt
  "$X/strike" --file "$F" --council "$WORDS" --notes paper/notes_$n.txt --slots slots_$n.txt --settings fcpa6,trap6 --seed 1317942 --deals 300 --count 8 --threads $T --to strikes/$n >> strikes.log 2>&1;;
weak|seven)
  [ $1 = seven ] && { more=-seven; versions() { printf 'todayseven\tsalt=1&home=seat&pays=0.07&credit=7.5\n'; }; }
  for first in ${BLOCKS:-0 40}; do for a in formula:TDR:1317951 amateur:GTD:1317952 learned:GR:1317953 gut::1317954; do IFS=: read -r kind letters cards <<< "$a"
    run weak/$kind${more:-}-$(printf %03d $first).csv "$X/room" --file "$F" --arms "$(versions | cut -f2 | sed "s/home=seat/&${letters:+\&kinds=$letters}/" | paste -sd,)" --table $kind --tables 1316697 --seed $cards \
      --first $first --sessions 40 --hands 300 --price 60
  done; done;;
esac
log "$1 ended"
