#!/bin/bash
# fits.sh FILL OUT: the evenings of README.md: every kind and lambda on the same cards at a live council that is told that it sits alone and keeps the bits of every kind (log=on), beside four of each lab stranger.
# From outside: FULL, SMALL, SECOND (lab files in the form 'FILE?tables=DIR&read=RULES&map=1'), TOLD (the council's words), WAYS (as LAMBDA:KIND, or whole words for fill.rs), PASSES (each is 6 evenings, from 0).
set -uo pipefail
B=${1:?}; O=${2:?}
for pass in ${PASSES:-0}; do for way in ${WAYS:?}; do for at in small second; do [ $at = small ] && x=$SMALL first=0 || x=$SECOND first=1000
  case $way in *:*:*) who=$way;; *) who=fits:${SETTING:-trap-quiet}:$way;; esac
  to=$O/$at/$pass; name=${who//:/_}; [ -e "$to/$name.done" ] && continue; mkdir -p "$to"
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --who "$who" --seed "${SEED:-1321671}" --first $((first + 6 * pass)) --sessions 6 --council "$TOLD&log=on" ${MORE:-} --to "$to" >> "$to/said.txt" 2>&1 < /dev/null && touch "$to/$name.done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; done; echo "all played"
