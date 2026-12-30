#!/bin/bash
# fifth.sh FILE CARDS ROOM SESSIONS [TABLE...]: B with our own file as a fifth plan in its play-outs (PLANNING.md, "The fifth plan inside the council"). The ladder's own cards, blocks of 8 sessions.
# FILE, CARDS, ROOM and OUT as in ladder.sh. Rows go to fifth/TABLE-BLOCK.csv. The same command goes on after a stop.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/fifth"
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02'; n=8
[ $# = 0 ] && set -- folk formula amateur learned gut
for b in $(seq 0 $((N / n - 1))); do for t in "$@"; do f=$O/fifth/$t-$(printf %02d "$b"); [ -s "$f.csv" ] && continue
  W=1316671; case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659 W=1317849;; gut) S=1320660 W=1316650;; *) echo "which table?"; exit 1;; esac
  if "$X" --file "$F" --arms "$B,$B&plans=file,$B&plans=file-before" --table "$t" --tables $W --seed $S --first $((n * b)) --sessions $n --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $b" >> "$O/fifth.txt"; else echo "$(date -u +%T) $t $b FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/fifth.txt"; exit 1; fi
done; done
echo "$(date -u +%T) ended" >> "$O/fifth.txt"
