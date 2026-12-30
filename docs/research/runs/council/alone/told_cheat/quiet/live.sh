#!/bin/bash
# live.sh FILL OUT: the best plan (plan.py --plan) at the built word upper=6:RATE, and beside it on the same cards the striker who takes all at the told form without a lid (README.md, "Live").
# FILL: fill.rs of this branch built in a tree of claude/mixed-pots-1 with the word (3caba5381). From outside: FULL, SMALL, SECOND as in quiet.sh, PLAN (the plan's file without -small.txt), RATE, FIRST and N (evenings).
set -uo pipefail
B=${1:?}; O=${2:?}; T='salt=1&home=seat&pays=0.19&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.04&shared=off'
for at in small second; do for way in plan loud; do [ $at = small ] && x=$SMALL first=${FIRST:-0} || x=$SECOND first=$((1000 + ${FIRST:-0}))
  [ $way = plan ] && who=quiet:trap-all:plan words="$T&credit=60&door=0.02&upper=6:$RATE" || { who=quiet:trap-all:0; words="$T&credit=900"; }
  to=$O/$way/$at/${FIRST:-0}; [ -e "$to/done" ] && continue; mkdir -p "$to"
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --who $who --plan "$PLAN-$at.txt" --seed "${SEED:-1321665}" --first $first --sessions "${N:-12}" --council "$words" --to "$to" >> "$to/said.txt" 2>&1 < /dev/null && touch "$to/done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; echo "all played"
