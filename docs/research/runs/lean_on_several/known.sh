#!/bin/bash
# The rows of KNOWN.md: what somebody who knows how we play a flop or a turn wins from it. known.sh PROGRAM(known) OUT flop|turn [NUMBERS FIRST SEED-SHIFT]: table numbers of 400 hands, one spot of ONE_IN. TABLES="small": only these. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). A block that is there isn't played again.
set -eu
M=$1 O=$2 STREET=$3 MANY=${4:-20} FIRST=${5:-0} SHIFT=${6:-0} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
THINKS="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FOUR= ASK=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do f="$B/${x%:*}/small.bps?tables=$A/${x#*:}"; FOUR="$FOUR&lean-on=$f" ASK="$ASK&adviser${ASK:+-and}=$f"; done
ASK="$ASK&adviser-form=mean&adviser-streets=flop+turn+river"
FREE="$THINKS&lean=0.5$FOUR&lean-streets=flop+turn+river&lean-known=0"      # half the trust, no brake
case $STREET in      # today's thinking comes first, by itself
  flop) END="&lean-ends=files:flop" OTHER="&lean-ends=on:flop" NUMBER=1; ALSO=("over:$FREE$END@$FIVE");;      # and he goes on from the flop's end as the book does that he is, as in EQUALS.md's second form
  turn) END= OTHER="&lean-ends=files:turn" NUMBER=4; ALSO=("over:$THINKS&lean=0.5$FOUR&lean-streets=turn+river@$FIVE" "over:$FREE@$FIVE");;      # the form of the refused exam, which stays; the same without the brake
  *) echo "flop or turn"; exit 2;;
esac
for pick in ${PICK:-0.01 0.1}; do ALSO+=("over:$FREE$END&lean-pick=$pick@$FIVE"); done      # of its mixed moves, each at least so often, the one that wins the most from the books is made
ALSO+=("over:$FREE$OTHER&lean-pick=0.01@$FIVE")      # the same with the round's other end: on the flop he goes on as our file does, on the turn as the book does that he is
# By play-outs, a thousand for each of the files and moves and hands: an hour of a core and more for one flop.
[ "${PLAYOUTS:-no}" = no ] || ALSO+=("over:$FREE$END$ASK&adviser-among=0.01@$FIVE" "over:$FREE$END$ASK&adviser-lead=1&adviser-blinds=0.5@$FIVE")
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
