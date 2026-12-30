#!/bin/bash
# README.md here, our side: the told form with purses of 900 (its book is kept), 20, 5 and 20 with debts=on, on the lab files (../../among_strangers/files.sh, in $W) at mixed tables. mixed.sh OUT. Goes on after a stop.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; O=${1:?}; mkdir -p "$O"; B=$(git rev-parse --show-toplevel)/engine/target/release/examples/room; R="read=never-all-in+near-all-in&map=1"; arms=
for c in 900 20 5 '20&debts=on'; do arms="$arms,salt=1&home=seat&pays=0.19&credit=$c&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.04&shared=off"; done
declare -A HIS=([4]="$L/stranger4.bps?tables=$L/k40t&$R" [3]="$L/stranger3.bps?tables=$L/k10t&$R")
cards=1320592 n=12; [ -z "${PRACTICE:-}" ] || cards=1320638 n=2
for r in 0 1; do for weak in 2 3; do for kind in gut folk formula amateur learned; do      # the strangers change places from table to table, so that a stop leaves both
  case $kind$weak in *2) his=$((r ? 3 : 4));; *) his=$((r ? 4 : 3));; esac
  people=1316671 first=$((155000 + 100 * r + 50 * (weak - 2))); [ $kind != folk ] || { people=1317859; first=$((first - 15000)); }
  f=$O/m$weak-$kind-$his; [ ! -s "$f.csv" ] || continue
  "$B" --file "$L/ours.bps?tables=$L/k60&$R&patch=$L/real/mend.patch?from=1.6" --strong "${HIS[$his]}" --weak $weak --table $kind --tables $people --seed $cards --first $first --sessions $n --hands 300 --price 60 --threads 4 \
    --arms "${arms#,}" --out "$f.part" --moves "$f.moves.csv" --books "$f.books" > "$f.txt" 2>&1 < /dev/null && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $(basename "$f")"
done; done; done
