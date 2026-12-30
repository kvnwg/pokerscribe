#!/bin/bash
# ladder.sh FILE CARDS ROOM UNTIL [RIGHT...]: the ladder of README.md, whole rounds of 4 sessions a table until the hour UNTIL (seconds since 1970). The same command goes on after a stop.
# FILE in its small form, CARDS its card groups, ROOM the program `room`. RIGHT: the right kind at each table, as formula=G. OUT (~/rest) gets rows/.
# TABLES: only these tables (one a machine). ONLY=file: rungs 1 to 3 alone, for the steps that hang on the file (waiting, paying, caution); no RIGHT is needed then. FIRST: the round to begin with (0). SMALL=1: a try of a minute.
set -uo pipefail
F="${1:?}?tables=${2:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${3:?}; UNTIL=${4:?}; shift 4; O=${OUT:-$HOME/rest}; mkdir -p "$O/rows"; T=${T:-4}
B='salt=1&home=seat&agree=off'; P='pays=0.19&credit=60&copies=2&counts=now&lent=1'; FIT='pull=1:1:0.03'; FREE="$B&gate=off&margin=0&hedge=0&$FIT"; SEEN=2000 n=4 hands=300; [ "${SMALL:-0}" = 1 ] && SEEN=50 n=1 hands=30
FILE_ARMS="$B&$P&bluffs=agree&$FIT&rise=0.02,$B&$P&bluffs=off&sizes=agree&$FIT&rise=0.02,$B&bluffs=agree&$FIT&rise=0.02,$B&bluffs=agree&gate=off&$FIT"
for r in $(seq "${FIRST:-0}" 199); do for t in ${TABLES:-formula amateur learned folk}; do
  f=$O/rows/$t-$(printf %02d "$r"); [ -s "$f.csv" ] && continue; [ "$(date +%s)" -ge "$UNTIL" ] && break 2
  case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659;; *) echo "which table?"; exit 1;; esac
  W=1316671; [ "$t" = folk ] && W=1317849; [ "${SMALL:-0}" = 1 ] && S=1320692
  K=; for x in "$@"; do [ "${x%%=*}" = "$t" ] && K=${x#*=}; done
  A=$FILE_ARMS,$FREE
  if [ "${ONLY:-}" != file ]; then [ -n "$K" ] || { echo "which kind is right at $t?"; exit 1; }
    A="$A,$FREE&seen=$SEEN,$FREE&kinds=$K,$FREE&kinds=$K&seen=$SEEN,see=truth&margin=0&hedge=0,see=truth&margin=1&hedge=0.3"; [ "$t" = folk ] || A="$A,see=maker&margin=0&hedge=0"; fi
  if "$X" --file "$F" --arms "$A" --table "$t" --tables $W --seed $S --first $((n * r)) --sessions $n --hands $hands --price 60 --threads "$T" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $r" >> "$O/steps.txt"; else echo "$(date -u +%T) $t $r FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps.txt"; exit 1; fi
done; done
echo "$(date -u +%T) ended" >> "$O/steps.txt"
