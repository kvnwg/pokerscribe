#!/bin/bash
# tilt.sh FILE CARDS ROOM SESSIONS [TABLE...]: is the tilt the missing word? On the ladder's own cards (sessions 0 to SESSIONS - 1), beside its rungs without it. OUT as in ladder.sh; rows go to tilt/. ROOM needs `tilt=`.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/tilt"
FREE='salt=1&home=seat&agree=off&gate=off&margin=0&hedge=0&pull=1:1:0.03&tilt=1'
[ $# = 0 ] && set -- formula amateur learned
for t in "$@"; do f=$O/tilt/$t; [ -s "$f.csv" ] && continue
  case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; *) echo "which table?"; exit 1;; esac
  if "$X" --file "$F" --arms "$FREE,$FREE&seen=2000" --table "$t" --tables 1316671 --seed $S --first 0 --sessions "$N" --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t" >> "$O/tilt.txt"; else echo "$(date -u +%T) $t FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/tilt.txt"; exit 1; fi
done
echo "$(date -u +%T) ended" >> "$O/tilt.txt"
