#!/bin/bash
# paper.sh FILL OUT: the paper evenings of README.md: every way to fill the clean purse on the same cards, beside four of each of two lab strangers. Nobody acts on what is booked.
# From outside: FULL, SMALL, SECOND (lab files in the form 'FILE?tables=DIR&read=RULES&map=1'), WAYS (ways of play, in the order they are played), N (evenings beside each).
set -uo pipefail
B=${1:?}; O=${2:?}
for way in ${WAYS:?}; do for at in small second; do [ $at = small ] && x=$SMALL first=0 || x=$SECOND first=1000
  to=$O/$at; name=${way//:/_}; [ -e "$to/$name.done" ] && continue; mkdir -p "$to"
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --who "$way" --seed "${SEED:-1321661}" --first $first --sessions "${N:-24}" ${MORE:-} --to "$to" >> "$to/said.txt" 2>&1 < /dev/null && touch "$to/$name.done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; echo "all played"
