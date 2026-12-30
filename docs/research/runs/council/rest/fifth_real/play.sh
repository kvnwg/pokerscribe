#!/bin/bash
# play.sh ROOM UNTIL [FIRST_ROUND] [LAST_ROUND]: B, and B with our own file as a fifth plan (`plans=file`), on the sessions of the planning shares (../planning_build/play.sh, PART=bot: the same file, tables, cards
# and rounds of 8 sessions). FILE and CARDS: `five` in its small form and k200. OUT: ~/fifth-real. The same command goes on where it stopped. $0, 4 cores.
set -uo pipefail
X=${1:?}; UNTIL=${2:?}; A=${3:-100}; Z=${4:-107}; O=${OUT:-$HOME/fifth-real}; FILE=${FILE:-$HOME/bots/five/strategy.bps} CARDS=${CARDS:-$HOME/abstraction/k200}; mkdir -p "$O/build"
F="$FILE?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1"
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&rise=0.02&pull=1:1:0.03'
for r in $(seq $A $Z); do for t in folk formula amateur learned gut; do
  W=1316671; case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659 W=1317849;; gut) S=1320660 W=1316650;; esac
  f=$O/build/$t-$(printf %03d "$r"); [ -s "$f.csv" ] && continue; [ "$(date +%s)" -ge "$UNTIL" ] && { echo "$(date -u +%T) its time is over" >> "$O/build.txt"; exit 0; }
  nice "$X" --file "$F" --arms "$B,$B&plans=file" --table "$t" --tables $W --seed $S --first $((8 * r)) --sessions 8 --hands 300 --price 60 --threads 4 --out "$f.part" > "$f.txt" 2>&1 < /dev/null \
    && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $t $r" >> "$O/build.txt" || { echo "$(date -u +%T) $t $r FAILED: $(tail -c 300 "$f.txt")" >> "$O/build.txt"; exit 1; }
done; done; echo "$(date -u +%T) ALL PLAYED" >> "$O/build.txt"
