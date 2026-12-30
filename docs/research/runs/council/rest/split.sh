#!/bin/bash
# split.sh FILE CARDS ROOM ROUNDS RIGHT...: the ladder's last step in its three parts, on the ladder's own cards (rounds 0 to ROUNDS - 1). OUT as in ladder.sh; rows go to split/.
# ROOM needs `told=`. RIGHT as in ladder.sh: formula=T. SMALL=1: a try of a minute.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; ROUNDS=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/split"
SEEN=2000 n=4 hands=300; [ "${SMALL:-0}" = 1 ] && SEEN=50 n=1 hands=30
for r in $(seq "${FIRST:-0}" $((ROUNDS - 1))); do for x in "$@"; do t=${x%%=*} K=${x#*=}
  f=$O/split/$t-$(printf %02d "$r"); [ -s "$f.csv" ] && continue
  case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; *) echo "which table?"; exit 1;; esac; [ "${SMALL:-0}" = 1 ] && S=1320692
  A=; for p in holds answers leads holds+answers holds+leads answers+leads; do A="$A,salt=1&home=seat&agree=off&gate=off&margin=0&hedge=0&pull=1:1:0.03&kinds=$K&seen=$SEEN&told=$p"; done
  if "$X" --file "$F" --arms "${A#,}" --table "$t" --tables 1316671 --seed $S --first $((n * r)) --sessions $n --hands $hands --price 60 --threads "${T:-4}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $r" >> "$O/split.txt"; else echo "$(date -u +%T) $t $r FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/split.txt"; exit 1; fi
done; done
echo "$(date -u +%T) ended" >> "$O/split.txt"
