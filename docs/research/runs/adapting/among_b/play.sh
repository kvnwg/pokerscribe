#!/bin/bash
# The plain file and the same file with the word `tiny-bets`, each alone among five of the outside bot, on the same cards. $0, offline, our own programs only.
#   EXAM=(the program `exam`, built from commit 67cd302a1) FILE=big-tree-small CARDS=its-200-groups B="plcp:SMALL-FILE?tables=ITS-GROUPS" bash play.sh OUT
# 50,000 sessions of 300 hands, seed 1,316,640, first session 300,000: the 300 sessions that were asked for, then the rest in pieces of 5,000. What is there isn't played again.
O=${1:?}; mkdir -p "$O"
P="blueprint:${FILE:?}?tables=${CARDS:?}&read=never-all-in+near-all-in&map=1"; M=${P/near-all-in/near-all-in+tiny-bets}
one() { # first session, how many, how many to keep by themselves
  [ -s "$O/$1.json" ] || { "${EXAM:?}" play --seed 1316640 --first $1 --table "strong:${B:?}" --arms "$P,$M" --sessions $2 --keep $3 --threads "${T:-4}" > "$O/$1.part" && mv "$O/$1.part" "$O/$1.json"; } || { echo "$1 FAILED"; exit 1; }
}
one 300000 300 300; one 300300 4700 0
for ((i = 305000; i < 350000; i += 5000)); do one $i 5000 0; done
echo "$(date -u +%T) $(ls "$O"/*.json | wc -l) pieces there"
