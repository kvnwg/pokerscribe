#!/bin/bash
# The rows of OWN_LEAN.md: own_lean.sh STRONG_MAP OUT [SIZE BLOCKS SEED-SHIFT]. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS), checked by the exam's sha256 elsewhere.
# STREET=2 begins on the turn and leans on turn and river. A block that is there isn't played again.
set -eu
M=$1 O=$2 SIZE=${3:-40000} BLOCKS=${4:-"0 1 2 3 4 5"} SHIFT=${5:-0} STREET=${STREET:-3} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
case $STREET in
  3) THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01" ON=river;;
  2) THINKS="streets=turn+river&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01" ON=turn+river;;
esac
HELP= FOUR= THREE=
for x in near:k60n elder:k60e other:k40o coarse:k12c; do f="$B/${x%:*}/small.bps?tables=$A/${x#*:}"
  HELP="${HELP}blueprint:$f&$T;" FOUR="$FOUR&lean-on=$f"; [ "$x" = coarse:k12c ] || THREE="$THREE&lean-on=$f"; done
lean() { echo "over:$THINKS&lean=$1$2&lean-streets=$ON@$FIVE"; }
for k in $BLOCKS; do for table in small second outside; do
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" seed=$((1322441 + SHIFT));;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1322442 + SHIFT));;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" seed=$((1322443 + SHIFT));;
  esac
  f=$O/$table-$k; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  "$M" --file "$FIVE" --others "$others" --helpers "$HELP$FIVE" --part two --from "$STREET" --first $((k * SIZE)) --hands "$SIZE" --draws 1000 --seed "$seed" --leads yes --threads 4 \
    --bot "over:$THINKS@$FIVE" --also "$(lean 0.5 "$FOUR");$(lean 0.75 "$FOUR");$(lean 1 "$FOUR");$(lean 0.75 "$THREE")" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl"
  echo "$(date -u +%FT%TZ) $table block $k: $(($(date +%s) - at)) s" >> "$O/steps.txt"
done; done
echo "$(date -u +%FT%TZ) ALL THERE" >> "$O/steps.txt"
