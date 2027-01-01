#!/bin/bash
# The folk's evenings of ../../council/rest/MORE_DICE_REAL.md priced anew, with everybody in the mood of his evening (../../council/rest/more_planning/MOODS.md): @folk K/4, in a tree of 3553ebe4dbabffdca506133fd1dc766401f5f945.
set -uo pipefail
ROWS=5d3c95d77ff8aef249cfca7aa56bcb3630f74008 MEND=88e73bba4d9bdc4e25d62684397e43f2ed97844a AT=docs/research/runs/council/rest
for c in $ROWS $MEND; do git cat-file -e "$c^{commit}" 2>/dev/null || git fetch -q origin "$c" || { echo "the commit $c can't be fetched"; exit 1; }; done
git checkout -q $ROWS -- $AT/more_dice_real && git checkout -q $MEND -- $AT/more_dice_real/again.sh $AT/more_planning/more_price.rs || exit 1
W=$HOME/queue/folk MACHINE=$1 bash $AT/more_dice_real/again.sh || exit 1
cp "$HOME/queue/folk/again-${1/\//-of-}.tar.xz" "$OUT/"
