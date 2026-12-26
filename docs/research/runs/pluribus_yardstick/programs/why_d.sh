#!/bin/bash
# why.sh for D, on hands of `d-among-yards` that were read at 13:45 UTC on 26 December (it explains and judges nothing). $0.
#   FORKS=... BIG=... OUT=folder MINUTES=M  bash why_d.sh FIRST COUNT [ARMS]
# ARMS, by default "told none": told = D told how the yardsticks really play; none = D without its 20% "any hand"; five = D with 5%.
set -uo pipefail
FORKS=${FORKS:?}; OUT=${OUT:?}; BIG=${BIG:?}; mkdir -p "$OUT"
HOW="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&known=0.01"
YARD="yardstick:@$BIG"; THEM=$(sed 's/&/%26/g; s/@/%40/g' <<< "$YARD"); ARMS=
for a in ${3:-told none}; do case $a in told) x="&told=$THEM";; none) x=;; five) x="&blind=0.05";; *) exit 1;; esac; ARMS="$ARMS,over:$HOW$x@$BIG"; done
f="$OUT/why-d-$(tr -d ' ' <<< "${3:-told none}")-$1.jsonl"; touch "$f"
"$FORKS" --plain "$BIG" --arms "${ARMS#,}" --table "bot:free:$YARD" --seed 1319141 --hands 20 --first "$1" --count "$2" --pairs 1000 --ways own,all --threads "${T:-4}" --minutes "${MINUTES:-999}" --done "$f" >> "$f" 2> "$f.err" || { echo "why_d FAILED: $(tail -1 "$f.err" | cut -c1-200)"; exit 1; }
echo "$(date -u +%FT%TZ) why_d from $1: $(wc -l < "$f") table numbers"
