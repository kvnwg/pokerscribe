#!/bin/bash
# README.md here: does planning ahead (ahead=12:2 behind trust=10:0.3) pay at the mixed tables, too? play.sh OUT HH:MM. Rounds of 4 sessions at each of the 16 tables of ../upper/lines.sh, the same cards to the seed:
# a (the told form) and then b (our best bot untold), and the next round of both; no table is begun after HH:MM (UTC). The same forms without the two words were played before, ../upper/. CHECK=1: those two forms again,
# at two tables, 4 sessions: they have to come out as before to the last digit, and their core seconds are the ones to compare with. Lab files in $W, the joined program in $ROOM. Goes on after a stop.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; O=${1:?}; UNTIL=${2:?}; mkdir -p "$O"; B=${ROOM:?}; R="read=never-all-in+near-all-in&map=1"; TIMEFORMAT="%U %S"
COUNCIL="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"; AHEAD="&ahead=12:2&trust=10:0.3"
TOLD="$COUNCIL&rise=0.04&shared=off&door=0.02&fits=10:0.3" OURS="$COUNCIL&rise=0.02"
FILE="$L/ours.bps?tables=$L/k60&$R&patch=$L/real/mend.patch?from=1.6"
declare -A HIS=([4]="$L/stranger4.bps?tables=$L/k40t&$R" [3]="$L/stranger3.bps?tables=$L/k10t&$R")
play() { # name arm round r weak kind
  local his; case $6$5 in *2) his=$(($4 ? 3 : 4));; *) his=$(($4 ? 4 : 3));; esac
  local people=1316671 first=$((155000 + 100 * $4 + 50 * ($5 - 2) + 4 * $3)) f=$O/$1-$3-m$5-$6-$his; [ $6 != folk ] || { people=1317859; first=$((first - 15000)); }
  [ ! -s "$f.csv" ] || return 0; [ "$(date -u +%H:%M)" \< "$UNTIL" ] || return 1
  { time "$B" --file "$FILE" --strong "${HIS[$his]}" --weak $5 --table $6 --tables $people --seed 1320592 --first $first --sessions 4 --hands 300 --price 60 --threads 4 --arms "$2" --out "$f.part" --moves "$f.moves.csv" --books "$f.books" \
    > "$f.txt" 2>&1 < /dev/null; } 2> "$f.time" && [ -s "$f.part" ] && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $(basename "$f") $(cat "$f.time")"
}
if [ -n "${CHECK:-}" ]; then for t in "2 formula" "3 folk"; do play told "$TOLD" 0 0 $t; play ours "$OURS" 0 0 $t; done; exit; fi
for round in 0 1 2; do for arm in a b; do [ $arm = a ] && words=$TOLD$AHEAD || words=$OURS$AHEAD
  for r in 0 1; do for weak in 2 3; do for kind in formula folk amateur learned; do play $arm "$words" $round $r $weak $kind || exit 0; done; done; done
done; done
