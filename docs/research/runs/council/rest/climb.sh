#!/bin/bash
# climb.sh TABLE FILE CARDS ROOM UNTIL: the ways to climb of README.md beside each other in the exam's form, whole rounds of 8 sessions until the hour UNTIL (seconds since 1970). One table a machine.
# The same command goes on after a stop. TABLE: formula, amateur, learned, gut or folk. OUT (~/rest) gets climb/. Cards nobody has played (sessions from 80 on; FROM=50 begins 40 rounds later, for a second machine at the same table). FORM: trim (B, the usual one) or lent (A); one OUT a form. SMALL=1: a try of a minute or two. ROOM needs `start=` and `told=`.
# PART=ways plays the form as it is and ways 1 and 2, PART=told the three ceilings alone, for a second machine on the same cards: climb.py puts them side by side session by session.
set -uo pipefail
t=${1:?}; F="${2:?}?tables=${3:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${4:?}; UNTIL=${5:?}; O=${OUT:-$HOME/rest}; mkdir -p "$O/climb"
case ${FORM:=trim} in trim) MAY='bluffs=off&sizes=agree';; lent) MAY='bluffs=agree';; *) echo "FORM=trim or lent"; exit 1;; esac
A="salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&$MAY&rise=0.02"; NOW="$A&pull=1:1:0.03" WIDE="$A&pull=1:2:0.03" W=1316671 n=8 hands=300
[ "${SMALL:-0}" = 1 ] && n=1 hands=30
ARMS="$NOW,$NOW&start=1,$WIDE,$WIDE&start=1"; TOLD=",$NOW&told=answers,$NOW&told=answers&by=words,$NOW&told=answers&by=mean"
case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659 W=1317849 TOLD=;; gut) S=1320660 W=1316650 TOLD=;; *) echo "which table?"; exit 1;; esac
case ${PART:=all} in all) ARMS=$ARMS$TOLD END=;; ways) END=;; told) [ -n "$TOLD" ] || { echo "nobody can be told at $t"; exit 1; }; ARMS=${TOLD#,} END=-told;; *) echo "PART=all, ways or told"; exit 1;; esac
[ "${SMALL:-0}" = 1 ] && S=1320692
for r in $(seq "${FROM:-10}" $((${FROM:-10} + 39))); do f=$O/climb/$t-$(printf %03d "$r")$END; [ -s "$f.csv" ] && continue; [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$X" --file "$F" --arms "$ARMS" --table "$t" --tables $W --seed $S --first $((8 * r)) --sessions $n --hands $hands --price 60 --threads "${T:-$(nproc)}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $r" >> "$O/climb.txt"; else echo "$(date -u +%T) $t $r FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/climb.txt"; exit 1; fi
done
echo "$(date -u +%T) $t ended" >> "$O/climb.txt"
