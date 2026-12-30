#!/bin/bash
# strikes.sh SHARE FILE CARDS BIN [WAY...]: what a cheat who knows everything but the cards wins from open councils with each way (ways.txt; without a WAY: safer, then fitted), on the same deals.
# $0, a free machine with 4 cores; FILE in its small form, CARDS the k200 tables, BIN the folder that holds examples/{warm,strike,lone}. The same command goes on after a stop.
# The steps are those of ../../bold/safety and ../../bold/prices, with the seeds of ../../bold/prices, so every row stands beside the first rented job's.
#   early, late              five of ours after `small:1`: at the first count of hands at which they are open, or after 100 hands
#   gives-early, gives-late  the same after `gives:6`
#   twice                    two of ours and three plain files after `gives:6`, early
#   formula, amateur, learned   one of ours alone among five weak players, 32 sessions
# SMALL=1: a try of a few minutes.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); SHARE=$1; export FILE=$2 TABLES=$3 BIN=$4 T=${T:-4}; O=${OUT:-$HOME/safer}; mkdir -p "$O"; shift 4; [ $# -gt 0 ] || set -- safer fitted
kit=$O/kit/council/bold; [ -d "$kit" ] || { mkdir -p "$kit" && cp "$D"/../../*.py "$O/kit/council/" && cp -r "$D/../../bold/safety" "$D/../../bold/prices" "$kit/"; }
cat "$D/../../bold/prices/ways.txt" "$D/ways.txt" > "$kit/prices/ways.txt"
if [ "${SMALL:-0}" = 1 ]; then deals=6 slots="0 1" each=1 sessions="0 1" few=1; else deals=300 slots="0 4 8 12" each=4 sessions="0 8 16 24" few=8; fi
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
run() { OUT=$1 bash "$kit/prices/run.sh" "$2" > /dev/null || return 1; case $2 in notes:*) ;; *) tail -1 "$1/steps.txt" | grep -q ': 0$';; esac; }
notes() { [ -s "$O/notes/$1.slots" ] || run "$O" "notes:$2:fitted:$3"; [ -s "$O/notes/$1.slots" ] || { say "NO NOTES $1"; exit 1; }; }
strikes() { # notes, way, attackers
  for k in $slots; do [ -e "$O/done-$1-$2-$k" ] && continue
    FIRST=$k run "$O" "strike:$1:$2:$3:1320363:$deals:$each" && touch "$O/done-$1-$2-$k" && say "WHOLE $1 $2 slots from $k" || { say "FAILED $1 $2 slots from $k"; exit 1; }; done; }
alone() { # way, kind
  for k in $sessions; do [ -e "$O/done-$1-$2-$k" ] && continue
    KINDS=$2 run "$O/lone-$k" "lone:$1:trap6+trap-all+fcpa6:$deals:$few --first $k --books 1" && touch "$O/done-$1-$2-$k" && say "WHOLE $2 $1 sessions from $k" || { say "FAILED $2 $1 sessions from $k"; exit 1; }; done; }
all=trap6+trap-all+fcpa6 two=trap6+trap-all; who() { [ "${1#fitted}" = "$1" ] && echo $all || echo $two; }      # after `gives:6` the fitted way meets the two worst only
case $SHARE in
early|late) notes small1-fitted-$SHARE small:1 $SHARE; for w in "$@"; do strikes small1-fitted-$SHARE "$w" $all; done;;
gives-early|gives-late) h=${SHARE#gives-}; notes gives6-fitted-$h gives:6 $h; for w in "$@"; do strikes gives6-fitted-$h "$w" "$(who "$w")"; done;;
twice) notes gives6-fitted-early gives:6 early; for w in "$@"; do strikes gives6-fitted-early "${w}two" "$(who "$w")"; done;;
formula|amateur|learned) for w in "$@"; do alone "$w" $SHARE; done;;
*) echo "which share?"; exit 1;;
esac
say "$SHARE ended"
