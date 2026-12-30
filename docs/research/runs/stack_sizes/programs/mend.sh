#!/bin/bash
# The mends of README.md at one depth, on the deals of think.sh there. In parts of ten numbers, so that it goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder bash mend.sh DEPTH free|loan [strong]      50 or 200; strong: the strangers alone
# free: the thinking over the 100-file without known=; at 200 blinds also with known= that rests where the file is lost (unless=lost). loan: the 100-file with the D-file's play before the flop, first with today's words, then without known=.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; DEPTH=$1; WHAT=$2; ONLY=${3:-}; . "$D/names.sh"; mkdir -p "$OUT"
case $DEPTH in 50) S=1320755; W=1320757;; 200) S=1320756; W=1320758;; esac
FREE=${THINK/&known=0.01/}
case $WHAT in
  free) P=$(plain o100); ARMS="over:$FREE@$P"; [ "$DEPTH" = 200 ] && ARMS="$ARMS,over:$THINK&unless=lost@$P";;
  loan) P="borrow:$(plain o100)|$(plain "o$DEPTH")&when=pre"; ARMS="over:$THINK@$P,over:$FREE@$P";;
esac
part() { # table's name, table, seed, players, numbers
  for ((first = 0; first < $5; first += 10)); do
    f="$OUT/mend-$DEPTH-$WHAT-$1-$(printf %04d $first).jsonl"; [ -s "$f" ] && continue
    "$BIN/examples/forks" --plain "$P" --arms "$ARMS" --seed "$3" --table "$2" --players "$4" --stacks "$DEPTH" --ways own,all --whole-from 20 --pairs 300 --hands 100 \
      --first $first --count 10 --threads "$T" --each no > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.err")"
  done; }
part strong "strong:$(plain "s$DEPTH")" $S 1316601 240
[ "$ONLY" = strong ] && { echo "$(date -u +%FT%TZ) mended $DEPTH $WHAT among strangers" | tee -a "$OUT/steps.txt"; exit 0; }
part formula formula $W 1316672 150; part amateur amateur $W 1316673 150; part learned learned $W 1316674 150
echo "$(date -u +%FT%TZ) mended $DEPTH $WHAT" | tee -a "$OUT/steps.txt"
