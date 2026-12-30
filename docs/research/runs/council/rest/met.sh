#!/bin/bash
# met.sh FILE CARDS ROOM SESSIONS [TABLE...]: does it pay to have met the crowd on earlier evenings? Cards that nobody has played (sessions from 32 on). OUT as in ladder.sh; rows go to met/. ROOM needs `met=`.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/met"
B='salt=1&home=seat&agree=off'; FREE="$B&gate=off&margin=0&hedge=0&pull=1:1:0.03"; A="$B&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=agree&pull=1:1:0.03&rise=0.02"
[ $# = 0 ] && set -- formula amateur learned folk
for t in "$@"; do f=$O/met/$t; [ -s "$f.csv" ] && continue; W=1316671
  case $t in formula) S=1320656 others='amateur*100+learned*100';; amateur) S=1320657 others='formula*100+learned*100';; learned) S=1320658 others='formula*100+amateur*100';;
    folk) S=1320659 W=1317849 others='formula*100+amateur*100+learned*100';; *) echo "which table?"; exit 1;; esac
  ARMS="$A,$A&met=$others"; [ "$t" = folk ] || ARMS="$ARMS,$A&met=$t*100,$FREE,$FREE&met=$t*100"
  if "$X" --file "$F" --arms "$ARMS" --table "$t" --tables $W --seed $S --first "${FIRST:-32}" --sessions "$N" --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t" >> "$O/met.txt"; else echo "$(date -u +%T) $t FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/met.txt"; exit 1; fi
done
echo "$(date -u +%T) ended" >> "$O/met.txt"
