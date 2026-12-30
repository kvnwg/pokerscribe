#!/bin/bash
# live.sh FILL OUT PLANS: the best plans at the built lock and the one who takes all without it, on the same cards (README.md, "Corrections", 18:23 UTC). PLANS: a folder with plan-STRANGER-KIND.txt (plan.py --write).
# From outside: FULL, SMALL, SECOND, TOLD as in fits.sh; PASSES of 8 evenings. FILL: fill.rs on the engine of claude/mixed-pots-1, d55288a3e, which has the word fits=.
set -uo pipefail
B=${1:?}; O=${2:?}; P=${3:?}
for pass in ${PASSES:-0 1 2 3 4}; do for way in second:D second:G second:0 small:G small:0; do at=${way%:*} kind=${way#*:}
  [ $at = small ] && x=$SMALL first=0 || x=$SECOND first=1000
  to=$O/$at/$pass; [ -e "$to/$kind.done" ] && continue; mkdir -p "$to"
  [ $kind = 0 ] && set -- fits:trap-quiet:0:G "$TOLD&log=on" || set -- fits:trap-quiet:plan:$kind "$TOLD&door=0.02&fits=${LINE:-10:0.3}&log=on" --plan "$P/plan-$at-$kind.txt"
  who=$1 words=$2; shift 2
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --who "$who" --seed "${SEED:-1321672}" --first $((first + 8 * pass)) --sessions 8 --council "$words" "$@" --to "$to" >> "$to/said.txt" 2>&1 < /dev/null && touch "$to/$kind.done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; echo "all played"
