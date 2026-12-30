#!/bin/bash
# climb.sh TABLE FILE CARDS ROOM UNTIL: the ways to climb of README.md beside each other in the exam's form, whole rounds of 8 sessions until the hour UNTIL (seconds since 1970). One table a machine.
# The same command goes on after a stop. TABLE: formula, amateur, learned, gut or folk. OUT (~/rest) gets climb/. Cards nobody has played (sessions from 80 on). SMALL=1: a try of a minute or two. ROOM needs `start=` and `met=`.
set -uo pipefail
t=${1:?}; F="${2:?}?tables=${3:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${4:?}; UNTIL=${5:?}; O=${OUT:-$HOME/rest}; mkdir -p "$O/climb"
A='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=agree&rise=0.02'; NOW="$A&pull=1:1:0.03" WIDE="$A&pull=1:2:0.03" W=1316671 n=8 hands=300 E=100
[ "${SMALL:-0}" = 1 ] && n=1 hands=30 E=3
case $t in formula) S=1320656 MET="formula*$E" OTHERS="amateur*$E+learned*$E";; amateur) S=1320657 MET="amateur*$E" OTHERS="formula*$E+learned*$E";; learned) S=1320658 MET="learned*$E" OTHERS="formula*$E+amateur*$E";;
  folk) S=1320659 W=1317849 MET= OTHERS="formula*$E+amateur*$E+learned*$E";; gut) S=1320660 W=1316650 MET= OTHERS="formula*$E+amateur*$E+learned*$E";; *) echo "which table?"; exit 1;; esac
ARMS="$NOW,$NOW&start=1,$WIDE,$WIDE&start=1,$NOW&met=$OTHERS"; [ -z "$MET" ] || ARMS="$ARMS,$NOW&met=$MET,$NOW&told=answers"
[ "${SMALL:-0}" = 1 ] && S=1320692
for r in $(seq 10 199); do f=$O/climb/$t-$(printf %03d "$r"); [ -s "$f.csv" ] && continue; [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$X" --file "$F" --arms "$ARMS" --table "$t" --tables $W --seed $S --first $((8 * r)) --sessions $n --hands $hands --price 60 --threads "${T:-$(nproc)}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $r" >> "$O/climb.txt"; else echo "$(date -u +%T) $t $r FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/climb.txt"; exit 1; fi
done
echo "$(date -u +%T) $t ended" >> "$O/climb.txt"
