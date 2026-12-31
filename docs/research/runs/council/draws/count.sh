#!/bin/bash
# count.sh PLANNER OUT: step 3 of README.md, in how many hands of an evening the gate is open to a cheat who only strikes, by B's notes with the word and without, on the same 40 evenings beside each of two lab strangers (as ../alone/told_cheat/count.sh). No council is struck.
# From outside, as in play.sh: FILE, SMALL, SECOND (lab files in the form FILE?tables=DIR&read=RULES).
set -uo pipefail
B=${1:?}; O=${2:?}; F="${FILE:?}&read=never-all-in+near-all-in&map=1"; KEEPS='&agree=off&pull=1:1:0.03&bluffs=off&sizes=agree'
for way in old real; do [ $way = old ] && k=$KEEPS || k="$KEEPS&draws=real"; for at in small second; do [ $at = small ] && x="$SMALL&map=1" first=0 || x="$SECOND&map=1" first=1000
  to=$O/$at-$way; [ -e "$to/done" ] && continue; mkdir -p "$to"
  "$B" --file "$F" --books 1 --keeps "$k" --who trap-all --seed 1321480 --hands 300 --threads 4 --to "$to" --beside strangers --strangers "$x;$x;$x;$x" --first $first --sessions "${N:-40}" > "$to/said.txt" 2>&1 < /dev/null && touch "$to/done" || { tail -3 "$to/said.txt"; exit 1; }
done; done
