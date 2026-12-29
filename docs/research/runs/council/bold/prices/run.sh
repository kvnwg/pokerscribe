#!/bin/bash
# The safety worker's steps (../safety/run.sh, unchanged) with this folder's ways.txt, and one step more. The same settings as there: OUT, FILE, TABLES, BIN, T, FIRST, KINDS.
#   notes:HOW:WAY:WHEN    somebody acts weak (`small:1`) before five councils of a WAY. WHEN early: 40 sessions, open after 5, 10, 20 or 40 hands, as there. late: 24 sessions of 100 hands.
#                         The notes are called HOW-WAY-WHEN without the colon of HOW: small1-fitted-late.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); kit=$(mktemp -d); trap 'rm -rf "$kit"' EXIT
ln -s "$D/../safety/run.sh" "$D/../safety/read.py" "$D/../safety/forms.txt" "$D/ways.txt" "$kit/"
F="${FILE:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"; mkdir -p "${OUT:?}/notes"
for step in "$@"; do case $step in
notes:*)
  IFS=: read -r _ how much way when <<< "$step"; n=$OUT/notes/$how$much-$way-$when; words=$(awk -F'\t' -v n="$way" '$1 == n { print $2 }' "$D/ways.txt")
  if [ "$when" = late ]; then hands=100 sessions=24 choose=late; else hands=5,10,20,40 sessions=40 choose=choose; fi
  "${BIN:?}/examples/warm" --file "$F" --council "salt=1&home=seat&pays=0.06&credit=900$words" --weak "$how:$much" --tables 1316671 --seed 1320361 --sessions $sessions --hands $hands \
    --write $sessions --odds "$n.odds" --threads "${T:-4}" --out "$n.part" > "$n.log" 2>&1 && mv "$n.part" "$n.txt" && python3 "$D/read.py" $choose "$n.odds" 16 > "$n.slots"
  echo "$(date -u +%FT%TZ) $step: $(wc -l < "$n.slots") sessions opened" >> "$OUT/steps.txt";;
# A way that ends with `two`: two open councils behind the attacker, and three plain files. The program is told so beside the number of the first session.
strike:*two:*) FIRST="${FIRST:-0} --councils 2" bash "$kit/run.sh" "$step";;
*) bash "$kit/run.sh" "$step";;
esac; done
