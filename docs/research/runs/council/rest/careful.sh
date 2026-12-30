#!/bin/bash
# careful.sh FILE CARDS ROOM SESSIONS: what the players' true answers to a bet are worth to B (`trim`), on the ladder's own cards (sessions 0 to SESSIONS - 1), where B itself has played already. OUT as in ladder.sh; rows go to careful/.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; O=${OUT:-$HOME/rest}; mkdir -p "$O/careful"
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02&told=answers'
for x in formula:1320656 amateur:1320657 learned:1320658; do t=${x%:*} f=$O/careful/${x%:*}; [ -s "$f.csv" ] && continue
  if "$X" --file "$F" --arms "$B" --table "$t" --tables 1316671 --seed "${x#*:}" --first 0 --sessions "$N" --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t" >> "$O/careful.txt"; else echo "$(date -u +%T) $t FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/careful.txt"; exit 1; fi
done
echo "$(date -u +%T) ended" >> "$O/careful.txt"
