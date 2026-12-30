#!/bin/bash
# answers.sh FILE CARDS ROOM SESSIONS [TABLE...]: where could the right answers to a bet come from? On the ladder's own cards (sessions 0 to SESSIONS - 1). OUT as in ladder.sh; rows go to answers/.
# ROOM needs `by=` and `met=`. SEED and FIRST: other cards (the practice ones, a repeat).
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/answers"
B='salt=1&home=seat&agree=off'; FREE="$B&gate=off&margin=0&hedge=0&pull=1:1:0.03"; A="$B&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=agree&pull=1:1:0.03&rise=0.02"
[ $# = 0 ] && set -- formula amateur learned
for t in "$@"; do f=$O/answers/$t; [ -s "$f.csv" ] && continue
  case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; *) echo "which table?"; exit 1;; esac
  ARMS="$FREE,$A,$A&told=answers,$A&told=answers&by=often,$FREE&told=answers,$FREE&met=$t*100"; for by in words often ours mean 100 tonight; do ARMS="$ARMS,$FREE&told=answers&by=$by"; done
  if "$X" --file "$F" --arms "$ARMS" --table "$t" --tables 1316671 --seed "${SEED:-$S}" --first "${FIRST:-0}" --sessions "$N" --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t" >> "$O/answers.txt"; else echo "$(date -u +%T) $t FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/answers.txt"; exit 1; fi
done
echo "$(date -u +%T) ended" >> "$O/answers.txt"
