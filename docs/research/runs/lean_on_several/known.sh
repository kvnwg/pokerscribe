#!/bin/bash
# The rows of KNOWN.md: what somebody who knows how we play a flop or a turn wins from it. known.sh PROGRAM(known) OUT flop|turn [NUMBERS FIRST SEED-SHIFT]: table numbers of 400 hands, one spot of ONE_IN. TABLES="small": only these. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). A block that is there isn't played again.
set -eu
M=$1 O=$2 STREET=$3 MANY=${4:-20} FIRST=${5:-0} SHIFT=${6:-0} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
THINKS="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FOUR=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do FOUR="$FOUR&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done
free() { echo "$THINKS&lean=$1$FOUR&lean-streets=flop+turn+river&lean-known=0$2"; }      # SHARE of the trust without the brake, and the words after it
case $STREET in      # today's thinking comes first, by itself. The ways stand in known_read.py in the same order
  flop) NUMBER=1 ON="&lean-ends=on:flop" FILES="&lean-ends=files:flop"      # from the flop's end he goes on as our file does, or as the book does that he is
    ALSO=("over:$(free 0.5 "$ON")@$FIVE" "over:$(free 0.75 "$ON")@$FIVE" "over:$(free 0.75 "$ON&lean-pick=0.01")@$FIVE" "over:$(free 0.75 "$ON&lean-pick=0.1")@$FIVE" "over:$(free 0.5 "$FILES&lean-pick=0.01")@$FIVE");;      # FLOP.md's form b; MORE_TRUST.md's; that, and of its mixed moves, each at least so often, the one that wins the most from the books is made; EQUALS.md's second form
  turn) NUMBER=4
    ALSO=("over:$THINKS&lean=0.5$FOUR&lean-streets=turn+river@$FIVE" "over:$(free 0.5 "")@$FIVE" "over:$(free 0.75 "")@$FIVE" "over:$(free 0.75 "&lean-pick=0.01")@$FIVE" "over:$(free 0.75 "&lean-pick=0.1")@$FIVE" "over:$(free 0.5 "&lean-pick=0.01")@$FIVE");;      # first the form of the refused exam, which stays
  *) echo "flop or turn"; exit 2;;
esac
if [ "${SET:-}" = hand ]; then      # the forms of BY_HAND.md instead: MORE_TRUST.md's with the mend first, then half, three quarters and nine tenths by hand
  HAND="&lean-ends=hand:$STREET&lean-blank=today"
  ALSO=("over:$(free 0.75 "${ON:-}&lean-blank=today")@$FIVE" "over:$(free 0.5 "$HAND")@$FIVE" "over:$(free 0.75 "$HAND")@$FIVE" "over:$(free 0.9 "$HAND")@$FIVE")
fi
for table in ${TABLES:-small second outside}; do
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" seed=$((1323680 + NUMBER + SHIFT));;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1323681 + NUMBER + SHIFT));;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" seed=$((1323682 + NUMBER + SHIFT));;
  esac
  f=$O/$STREET-$table-$FIRST; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  "$M" "$STREET" "over:$THINKS@$FIVE" "$others" "$seed" "$FIRST" "$MANY" 400 "${ONE_IN:-5}" "${THREADS:-4}" 0.01 also "${ALSO[@]}" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" \
    && echo "$(date -u +%FT%TZ) $STREET, $table from $FIRST: $(($(date +%s) - at)) s" >> "$O/steps.txt" || echo "$(date -u +%FT%TZ) $STREET, $table from $FIRST DIED" >> "$O/steps.txt"
done
