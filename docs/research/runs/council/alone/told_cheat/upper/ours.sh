#!/bin/bash
# README.md here, our side: at the mixed tables of ../purse/mixed.sh, on the same cards, the told form with each of the three upper lines and B untold, with their books. ours.sh OUT. With WEAK=1 at five weak
# ones (cards 1,320,596), B untold alone: its notes say how often each kind of players is over each line. Lab files (../../among_strangers/files.sh) in $W. Goes on after a stop.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; O=${1:?}; mkdir -p "$O"; B=${ROOM:-$(git rev-parse --show-toplevel)/engine/target/release/examples/room}; R="read=never-all-in+near-all-in&map=1"
COUNCIL="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"; BEST="$COUNCIL&rise=0.02"; arms=
[ -z "${WEAK:-}" ] || BEST="$BEST&log=on"      # and how far each player is from the weak kind that fits best
[ -n "${WEAK:-}" ] || for x in ${LINES_:-6:0.3 6:0.4 6:0.5}; do arms="$arms$COUNCIL&rise=0.04&shared=off&door=0.02&upper=$x,"; done
FILE="$L/ours.bps?tables=$L/k60&$R&patch=$L/real/mend.patch?from=1.6"
declare -A HIS=([4]="$L/stranger4.bps?tables=$L/k40t&$R" [3]="$L/stranger3.bps?tables=$L/k10t&$R")
play() { local f=$O/$1; shift; [ ! -s "$f.csv" ] || return; "$B" --file "$FILE" "$@" --hands 300 --price 60 --threads 4 --arms "$arms$BEST" --out "$f.part" --moves "$f.moves.csv" --books "$f.books" > "$f.txt" 2>&1 < /dev/null && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $(basename "$f")"; }
if [ -n "${WEAK:-}" ]; then
  cards=1320596 n=16; [ -z "${PRACTICE:-}" ] || cards=1320638 n=2
  declare -A STRONG=([stranger3]="${HIS[3]}" [stranger4]="${HIS[4]}" [ours]="$L/ours.bps?tables=$L/k60&$R")      # five of these, for the look at who a striker could hide behind
  for him in stranger3 stranger4 ours; do play "w0-$him-0" --strong "${STRONG[$him]}" --weak 0 --table formula --tables 1316671 --seed $cards --first 156000 --sessions $n; done
  for kind in gut folk formula amateur learned; do
    people=1316671 first=156000; [ $kind != folk ] || people=1317859 first=141000
    play "w5-$kind-0" --table $kind --tables $people --seed $cards --first $first --sessions $n
  done; exit
fi
cards=1320592 n=12; [ -z "${PRACTICE:-}" ] || cards=1320638 n=2
for r in 0 1; do for weak in 2 3; do for kind in gut folk formula amateur learned; do      # as in ../purse/mixed.sh, to the seed
  case $kind$weak in *2) his=$((r ? 3 : 4));; *) his=$((r ? 4 : 3));; esac
  people=1316671 first=$((155000 + 100 * r + 50 * (weak - 2))); [ $kind != folk ] || { people=1317859; first=$((first - 15000)); }
  play "m$weak-$kind-$his" --strong "${HIS[$his]}" --weak $weak --table $kind --tables $people --seed $cards --first $first --sessions $n
done; done; done
