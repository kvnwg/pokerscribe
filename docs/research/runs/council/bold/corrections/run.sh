#!/bin/bash
# The tables of README.md here. $0, offline, 4 cores, nothing heavy beside it. What is there already isn't done again: the same command goes on after a stop.
#   bash run.sh OUT a|b       tuning on our own practice players: OUT/a or OUT/b
#   bash run.sh OUT c         the fair comparison at the five kinds: OUT/c
# OUT/lab holds the lab file (../fielded/run.sh train), OUT/bin/room2 the `room` of rounds a and b, OUT/bin/room3 the one with `copies=` for c. FORMS: the forms. ROUNDS, N: rounds, and sessions a round and table.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); O=$(cd "${1:?}" && pwd); what=${2:?}; cd "$O" || exit 1; mkdir -p "$what"
ROOM=room2; [ "$what" = c ] && ROOM=room3; T=${THREADS:-4}; N=${N:-8}; F="$O/lab/five-time.bps?tables=$O/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1"
OPEN='salt=1&home=seat&pays=0.19&credit=900&agree=off&bluffs=agree'; FIELDED='salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree'
# table, the kinds asked, the players' seed, the cards' seed, the first session
case $what in
  a) FORMS=${FORMS:-$D/forms-a.txt}; ROUNDS=${ROUNDS:-5}; ways=("$OPEN")
     tables="G:TDR:1320442:1320451:0 T:GDR:1320442:1320452:0 D:GTR:1320442:1320453:0 R:GTD:1320442:1320454:0" ;;
  b) FORMS=${FORMS:-$D/forms-b.txt}; ROUNDS=${ROUNDS:-25}; ways=("$OPEN")
     tables="G:TDR:1320443:1320455:0 T:GDR:1320443:1320456:0 D:GTR:1320443:1320457:0 R:GTD:1320443:1320458:0" ;;
  c) FORMS=${FORMS:-$D/forms-c.txt}; ROUNDS=${ROUNDS:-25}; ways=("$OPEN" "$FIELDED")
     tables="formula:GTDR:1316671:1320461:80000 amateur:GTDR:1316671:1320462:80000 learned:GTDR:1316671:1320463:80000 gut:GTDR:1316671:1320464:80000 folk:GTDR:1317849:1320465:80000" ;;
  *) echo "no table $what"; exit 1 ;;
esac
log() { echo "$(date -u +%FT%TZ) corrections $*" | tee -a steps.txt; }
for ((round = 0; round < ROUNDS; round++)); do for table in $tables; do
  IFS=: read -r name kinds players cards first <<< "$table"; out=$what/$name-$(printf %02d $round); [ -s "$out.csv" ] && continue
  arms=""; for way in "${ways[@]}"; do while read -r _ words; do [ "$words" = - ] && words="" || words="&$words"; arms="$arms,$way&kinds=$kinds$words"; done < "$FORMS"; done
  bin/$ROOM --file "$F" --arms "${arms#,}" --table $name --tables $players --seed $cards --first $((first + round * N)) --sessions $N --hands 300 --price 60 --threads $T \
    --moves "$out.moves" --out "$out.part" > "$out.txt" 2>&1 < /dev/null && mv "$out.part" "$out.csv" && log "$what $round $(head -1 "$out.txt")" || log "$out FAILED: $(tail -c 200 "$out.txt")"
done; done
log "$what: all rounds are through"
