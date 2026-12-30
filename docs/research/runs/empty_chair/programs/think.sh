#!/bin/bash
# What the thinking adds to a file at a table with empty chairs (../README.md, step 3), by the forks of ../../exam/thinker. In parts of ten numbers, so the same command goes on after a stop. $0.
#   L=folder of train.sh BIN=folder with examples/forks OUT=folder bash think.sh N FILE [STRONG=240 WEAK=150]      for example: think.sh 3 o6
# N: how many sit there. STRONG and WEAK: numbers of 100 hands among strangers and at each weak kind. PRACTICE=1: cards that never count.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; N=$1; F=$2; STRONG=${3:-240}; WEAK=${4:-150}; mkdir -p "$OUT"
. "$D/../../stack_sizes/programs/names.sh"
case $N in 3) S=1320898; W=1320899;; 5) S=1320900; W=1320901;; esac
[ -n "${PRACTICE:-}" ] && S=1320916 && W=1320917
part() { # table's name, table, seed, players, numbers
  for ((first = 0; first < $5; first += 10)); do
    f="$OUT/think-$N-$F-$1-$(printf %04d $first).jsonl"; [ -s "$f" ] && continue
    "$BIN/examples/forks" --plain "$(plain "$F")" --arms "$(thinker "$F")" --seed "$3" --table "$2" --players "$4" --chairs "$N" --ways own,all --whole-from 20 --pairs 300 --hands 100 \
      --first $first --count 10 --threads "$T" --each no > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.err")"
  done; }
part strong "strong:$(plain "s$N")" $S 1316601 "$STRONG"
part formula formula $W 1316672 "$WEAK"; part amateur amateur $W 1316673 "$WEAK"; part learned learned $W 1316674 "$WEAK"
echo "$(date -u +%FT%TZ) thought $N $F" | tee -a "$OUT/steps.txt"
