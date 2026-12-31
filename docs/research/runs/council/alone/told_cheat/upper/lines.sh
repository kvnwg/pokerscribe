#!/bin/bash
# README.md here, "What each line keeps for us": at the mixed tables of ../purse/mixed.sh, on the same cards, the told form with its door and a line that shuts nobody out (fits=100:100), whose book holds everybody's
# bits, and B untold where its rows aren't there yet (OLD: a folder that has them). lines.sh OUT [OLD]. With ONE=10:0.1 that line alone, really played, at the first ONLY tables; KINDS=... only those kinds. Lab files in $W. Goes on after a stop.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; O=${1:?}; OLD=${2:-/none}; mkdir -p "$O"; B=${ROOM:-$(git rev-parse --show-toplevel)/engine/target/release/examples/room}; R="read=never-all-in+near-all-in&map=1"
COUNCIL="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"; TOLD="$COUNCIL&rise=0.04&shared=off&door=0.02"
FILE="$L/ours.bps?tables=$L/k60&$R&patch=$L/real/mend.patch?from=1.6"; done=0
declare -A HIS=([4]="$L/stranger4.bps?tables=$L/k40t&$R" [3]="$L/stranger3.bps?tables=$L/k10t&$R")
for r in 0 1; do for weak in 2 3; do for kind in ${KINDS:-formula folk amateur learned}; do      # as in ../purse/mixed.sh, to the seed
  case $kind$weak in *2) his=$((r ? 3 : 4));; *) his=$((r ? 4 : 3));; esac
  people=1316671 first=$((155000 + 100 * r + 50 * (weak - 2))); [ $kind != folk ] || { people=1317859; first=$((first - 15000)); }
  name=m$weak-$kind-$his f=$O/m$weak-$kind-$his; [ ! -s "$f.csv" ] || continue; [ $((done += 1)) -le ${ONLY:-99} ] || exit 0
  arms="$TOLD&fits=${ONE:-100:100}"; [ -n "${ONE:-}" ] || [ -s "$OLD/$name.csv" ] || arms="$arms,$COUNCIL&rise=0.02"
  "$B" --file "$FILE" --strong "${HIS[$his]}" --weak $weak --table $kind --tables $people --seed 1320592 --first $first --sessions 12 --hands 300 --price 60 --threads 4 --arms "$arms" --out "$f.part" --moves "$f.moves.csv" --books "$f.books" \
    > "$f.txt" 2>&1 < /dev/null && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $name"
done; done; done
