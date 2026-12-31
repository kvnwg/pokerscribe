#!/bin/bash
# quiet.sh FILL OUT: the evenings of README.md: every lambda on the same cards at a live council that is told that it sits alone, beside four of each of two lab strangers.
# From outside: FULL, SMALL, SECOND (lab files in the form 'FILE?tables=DIR&read=RULES&map=1'), TOLD (the council's words), WAYS (in the order they are played), PASSES (each is 12 evenings, from 0).
set -uo pipefail
B=${1:?}; O=${2:?}
for pass in ${PASSES:-0 1}; do for way in ${WAYS:?}; do for at in small second; do [ $at = small ] && x=$SMALL first=0 || x=$SECOND first=1000
  to=$O/$at/$pass; name=${way//:/_}; [ -e "$to/$name.done" ] && continue; mkdir -p "$to"
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --who "$way" --seed "${SEED:-1321663}" --first $((first + 12 * pass)) --sessions 12 --council "$TOLD" ${MORE:-} --to "$to" >> "$to/said.txt" 2>&1 < /dev/null && touch "$to/$name.done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; done; echo "all played"
