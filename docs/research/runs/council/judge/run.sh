#!/bin/bash
# The counted sessions of README.md, in blocks. $0, offline. A block that is there already isn't played again, so the same command goes on after a stop.
#   L=folder ROOM=target/release/examples/room bash run.sh data FIRST SESSIONS     the fitting data: seven tables, half by the average, half by "all agree"
# L holds the lab file mwi-1.bps and its card groups k60 (../planner/weak.sh's recipe). T: threads (4). TABLES="G amateur": only these.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; O='salt=1&home=seat'
F="${L:?}/mwi-1.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"; mkdir -p "$L/data"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
# table, the kinds asked, the players' seed, the cards' seed
ALL="G:TDR:1320321:1320302 T:GDR:1320321:1320303 D:GTR:1320321:1320304 R:GTD:1320321:1320305 formula:TDR:1316643:1320306 amateur:GTD:1316643:1320307 learned:GR:1316643:1320308"
case "${1:?}" in
data)
  first=${2:?}; n=${3:?}
  for a in $ALL; do IFS=: read -r table kinds players cards <<< "$a"; [[ " ${TABLES:-$table} " = *" $table "* ]] || continue
    for who in average agree; do
      words="$O&kinds=$kinds&log=on"; from=$first; if [ $who = average ]; then words="$words&agree=off"; else from=$((first + 5000)); fi
      out="$L/data/$table-$who-$first"; [ -s "$out.npz" ] && continue
      "${ROOM:?}" --file "$F" --arms "$words" --table $table --tables $players --seed $cards --first $from --sessions $((n / 2)) --hands 300 --price 60 --worth 240 --threads $T \
        --log "$out.log" --out "$out.csv" > "$out.txt" 2>&1 || { log "$out FAILED: $(tail -c 300 "$out.txt")"; exit 1; }
      python3 "$D/log.py" pack $kinds "$out.log" "$out.npz" && rm "$out.log"; log "$(head -1 "$out.txt")"
    done
  done;;
esac
log "$* ended"
