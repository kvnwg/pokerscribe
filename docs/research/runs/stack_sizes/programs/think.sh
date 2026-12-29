#!/bin/bash
# What the thinking adds to a file at other stacks (README.md, "The sizes"), by the forks of ../../exam/thinker. In parts of ten numbers, so that it goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder bash think.sh DEPTH FILE [MORE=1]      for example: think.sh 50 o50
# At 200 blinds the 100-file has a second arm, the same thinking with unless=lost.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; DEPTH=$1; F=$2; MORE=${3:-1}; . "$D/names.sh"; mkdir -p "$OUT"
case $DEPTH in 50) S=1320755; W=1320757;; 200) S=1320756; W=1320758;; esac
ARMS=$(thinker "$F"); [ "$DEPTH-$F" = 200-o100 ] && ARMS="$ARMS,$(thinker "$F" | sed 's/&known=0.01/&\&unless=lost/')"
part() { # table's name, table, seed, players, numbers
  for ((first = 0; first < $5; first += 10)); do
    f="$OUT/think-$DEPTH-$F-$1-$(printf %04d $first).jsonl"; [ -s "$f" ] && continue
    "$BIN/examples/forks" --plain "$(plain "$F")" --arms "$ARMS" --seed "$3" --table "$2" --players "$4" --stacks "$DEPTH" --ways own,all --whole-from 20 --pairs 300 --hands 100 \
      --first $first --count 10 --threads "$T" --each no > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.err")"
  done; }
part strong "strong:$(plain "s$DEPTH")" $S 1316601 $((240 * MORE))
part formula formula $W 1316672 $((150 * MORE)); part amateur amateur $W 1316673 $((150 * MORE)); part learned learned $W 1316674 $((150 * MORE))
echo "$(date -u +%FT%TZ) thought $DEPTH $F" | tee -a "$OUT/steps.txt"
