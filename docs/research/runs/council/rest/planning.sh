#!/bin/bash
# planning.sh FILE CARDS ROOM SESSIONS [TABLE...]: does somebody who knows everybody win far more by planning ahead (PLANNING.md)? On the ladder's own cards, blocks of 8 sessions from session FIRST (0) on.
# FILE, CARDS, ROOM and OUT as in ladder.sh; ROOM needs `later=`. Rows go to planning/TABLE-BLOCK.csv. The same command goes on after a stop.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; N=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/planning"
SEES='see=truth&margin=0&hedge=0'; n=8
[ $# = 0 ] && set -- folk formula amateur learned
for t in "$@"; do for b in $(seq $((${FIRST:-0} / n)) $(((${FIRST:-0} + N) / n - 1))); do f=$O/planning/$t-$(printf %02d "$b"); [ -s "$f.csv" ] && continue
  W=1316671; case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659 W=1317849;; *) echo "which table?"; exit 1;; esac
  if "$X" --file "$F" --arms "$SEES,$SEES&plans=file,$SEES&later=16" --table "$t" --tables $W --seed $S --first $((n * b)) --sessions $n --hands 300 --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $b" >> "$O/planning.txt"; else echo "$(date -u +%T) $t $b FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/planning.txt"; exit 1; fi
done; done
echo "$(date -u +%T) ended" >> "$O/planning.txt"
