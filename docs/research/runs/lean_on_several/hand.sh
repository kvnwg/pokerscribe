#!/bin/bash
# The rows of BY_HAND.md: hand.sh STRONG_MAP OUT flop|turn [SIZE BLOCKS SEED-SHIFT]. TABLES="small": only these. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). A block that is there isn't played again.
set -eu
M=$1 O=$2 STREET=$3 A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
SOLVES="live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
case $STREET in
  flop) THINKS="streets=flop+turn+river&live=98/16/s60&$SOLVES" AT=1 SEED=1323721 SIZE=${4:-4000} BLOCKS=${5:-"0 1 2 3 4 5"} NOW="&lean-ends=on:flop";;      # the form to beat is MORE_TRUST.md's on either round
  turn) THINKS="streets=turn+river&$SOLVES" AT=2 SEED=1323724 SIZE=${4:-9000} BLOCKS=${5:-"0 1 2 3"} NOW=;;
  *) echo "flop or turn, not $STREET"; exit 1;;
esac
SEED=$((SEED + ${6:-0}))
FOUR= ASK=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do f="$B/${x%:*}/small.bps?tables=$A/${x#*:}"; FOUR="$FOUR&lean-on=$f"; ASK="${ASK}blueprint:$f&$T;"; done
lean() { echo "over:$THINKS&lean=$1$FOUR&lean-streets=$STREET&lean-known=0&lean-blank=today$2@$FIVE"; }      # the forms a to d of BY_HAND.md, all without the brake and with the mend
HAND="&lean-ends=hand:$STREET"
ALSO="$(lean 0.75 "$NOW");$(lean 0.5 "$HAND");$(lean 0.75 "$HAND");$(lean 0.9 "$HAND")"
for k in $BLOCKS; do for table in ${TABLES:-small second outside}; do
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" seed=$SEED;;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((SEED + 1));;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" seed=$((SEED + 2));;
  esac
  f=$O/$STREET-$table-$k; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  "$M" --file "$FIVE" --others "$others" --helpers "$ASK$FIVE" --leads yes --part two --from $AT --to $AT --first $((k * SIZE)) --hands "$SIZE" --draws 1000 --seed "$seed" --threads 4 \
    --bot "over:$THINKS@$FIVE" --also "$ALSO" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && echo "$(date -u +%FT%TZ) $STREET $table block $k: $(($(date +%s) - at)) s" >> "$O/steps.txt" || echo "$(date -u +%FT%TZ) $STREET $table block $k DIED" >> "$O/steps.txt"
done; done
