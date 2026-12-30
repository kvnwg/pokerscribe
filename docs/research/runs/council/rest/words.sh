#!/bin/bash
# words.sh FILE CARDS ROOM SESSIONS [TABLE...]: new numbers, or new words? Four seers on the ladder's own cards (sessions 0 to SESSIONS - 1). OUT as in ladder.sh; rows go to words/. ROOM needs `see=words`.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/words"
[ $# = 0 ] && set -- formula amateur learned
for t in "$@"; do f=$O/words/$t; [ -s "$f.csv" ] && continue
  case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; *) echo "which table?"; exit 1;; esac
  A=; for w in strangers mean words fine; do A="$A,see=$w&margin=0&hedge=0"; done
  if "$X" --file "$F" --arms "${A#,}" --table "$t" --tables 1316671 --seed $S --first 0 --sessions "$N" --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t" >> "$O/words.txt"; else echo "$(date -u +%T) $t FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/words.txt"; exit 1; fi
done
echo "$(date -u +%T) ended" >> "$O/words.txt"
