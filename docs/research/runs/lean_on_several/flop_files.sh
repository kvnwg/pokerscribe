#!/bin/bash
# The dear form of FLOP.md at hands that flop.sh has played: flop_files.sh STRONG_MAP ROWS OUT SEED [FORMS]. ROWS: a block of flop.sh, every move in it is paid. Here nobody is paid again: each flop decision of ROWS is only
# asked what these forms would do there (`c`): a, half the trust, as in ROWS (so that the two can be held against each other); g, the same and the other player goes on from the flop's end as the five files do
# (lean-ends=files). FORMS: "a g" if not said. SEED: the one that ROWS were played with. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS).
set -eu
M=$1 ROWS=$2 OUT=$3 SEED=$4 A=$HOME/abstraction B=$HOME/bots
T="read=never-all-in+near-all-in+tiny-first&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
THINKS="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FOUR=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do FOUR="$FOUR&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done
lean() { echo "over:$THINKS&lean=$1$FOUR&lean-streets=flop&lean-known=0$2@$FIVE"; }
FORMS=${5:-a g} ALSO=; for x in $FORMS; do case $x in a) x=$(lean 0.5 "");; g) x=$(lean 0.5 "&lean-ends=files");; *) echo "which form is $x?"; exit 2;; esac; ALSO="$ALSO${ALSO:+;}$x"; done
# Whoever else sits there has done what he did: the rows have it. (--others and --helpers are wanted by the program and never asked.)
"$M" --file "$FIVE" --others "$FIVE" --helpers "$FIVE" --part two --from 1 --to 1 --seed "$SEED" --threads 4 --again "$ROWS" --mixes yes --also "$ALSO" > "$OUT.part" 2> "$OUT.txt" < /dev/null
mv "$OUT.part" "$OUT"
