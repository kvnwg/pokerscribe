#!/bin/bash
# Step 1 of ../README.md: today's council at strong and weak lab tables, with its books. notes.sh pick|check [practice]. Goes on after a stop.
set -uo pipefail
L=$HOME/three; B=$L/room; O=$HOME/gears/${1:?pick or check}; case $1 in pick) S=1321941 k=0;; check) S=1321942 k=1000;; *) exit 1;; esac
N=24; [ -z "${2:-}" ] || { S=1321971; O=$HOME/gears/practice; N=2; }; mkdir -p "$O"
R="read=never-all-in+near-all-in&map=1"; FILE="$L/base.bps?$R&patch=$L/mend.patch?from=1.6"
ARM="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02&log=on"
play() { local f=$O/$1; shift; [ ! -s "$f.done" ] || return 0; "$B" --file "$FILE" "$@" --seed $S --sessions $N --hands 300 --price 0 --threads 4 --arms "$ARM" --out "$f.csv" --books "$f.books" > "$f.txt" 2>&1 < /dev/null && date -u > "$f.done" && echo "$(date -u +%T) $(basename "$f")"; }
for him in other:$L/other.bps spec:$HOME/lab/G.bps; do play ${him%%:*} --strong "${him#*:}?$R" --weak 0 --table formula --tables 1316671 --first $((170000 + k)); done
for kind in formula amateur learned gut; do play $kind --table $kind --tables 1316671 --first $((170000 + k)); done
play folk --table folk --tables 1317859 --first $((155000 + k))
