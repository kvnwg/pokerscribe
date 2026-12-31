#!/bin/bash
# README.md here, our side: at the mixed tables of ../purse/mixed.sh, on the same cards, the form with a clean purse that never runs dry (its book is kept) and B untold; with PURSES='20:0.19 ...' those
# purses instead. ours.sh OUT. With WEAK=1 at five weak ones (cards 1,320,596). Lab files (../../among_strangers/files.sh) in $W. Goes on after a stop.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; O=${1:?}; mkdir -p "$O"; B=${ROOM:-$(git rev-parse --show-toplevel)/engine/target/release/examples/room}; R="read=never-all-in+near-all-in&map=1"
COUNCIL="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"; BEST="$COUNCIL&rise=0.02"; arms=
for c in ${PURSES:-900:0.19}; do arms="$arms$COUNCIL&rise=0.04&shared=off&door=0.02&clean=$c,"; done
[ -n "${PURSES:-}" ] && [ -z "${WEAK:-}" ] && arms=${arms%,} || arms="$arms$BEST"
FILE="$L/ours.bps?tables=$L/k60&$R&patch=$L/real/mend.patch?from=1.6"
declare -A HIS=([4]="$L/stranger4.bps?tables=$L/k40t&$R" [3]="$L/stranger3.bps?tables=$L/k10t&$R")
play() { local f=$O/$1; shift; [ ! -s "$f.csv" ] || return; "$B" --file "$FILE" "$@" --hands 300 --price 60 --threads 4 --arms "$arms" --out "$f.part" --moves "$f.moves.csv" --books "$f.books" > "$f.txt" 2>&1 < /dev/null && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $(basename "$f")"; }
if [ -n "${WEAK:-}" ]; then
  cards=1320596 n=16; [ -z "${PRACTICE:-}" ] || cards=1320638 n=2
  for kind in formula amateur learned; do play "w5-$kind-0" --table $kind --tables 1316671 --seed $cards --first 156000 --sessions $n; done; exit
fi
cards=1320592 n=12; [ -z "${PRACTICE:-}" ] || cards=1320638 n=2
for r in 0 1; do for weak in 2 3; do for kind in gut folk formula amateur learned; do      # as in ../purse/mixed.sh, to the seed
  case $kind$weak in *2) his=$((r ? 3 : 4));; *) his=$((r ? 4 : 3));; esac
  people=1316671 first=$((155000 + 100 * r + 50 * (weak - 2))); [ $kind != folk ] || { people=1317859; first=$((first - 15000)); }
  play "m$weak-$kind-$his" --strong "${HIS[$his]}" --weak $weak --table $kind --tables $people --seed $cards --first $first --sessions $n
done; done; done
