#!/bin/bash
# The rows of FLOP.md: flop.sh STRONG_MAP OUT [SIZE BLOCKS SEED-SHIFT]. TABLES="small": only these. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). A block that is there isn't played again.
set -eu
M=$1 O=$2 SIZE=${3:-4000} BLOCKS=${4:-"0 1 2 3 4 5"} SHIFT=${5:-0} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
THINKS="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FOUR= ASK=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do f="$B/${x%:*}/small.bps?tables=$A/${x#*:}"; FOUR="$FOUR&lean-on=$f"; ASK="${ASK}blueprint:$f&$T;"; done
lean() { echo "over:$THINKS&lean=$1$FOUR&lean-streets=flop&lean-known=0$2@$FIVE"; }      # the forms a to f of FLOP.md, all without the brake
ALSO="$(lean 0.5 "");$(lean 0.5 "&lean-ends=on");$(lean 0.75 "");$(lean 0.75 "&lean-ends=on");$(lean 1 "");$(lean 1 "&lean-ends=on")"
for k in $BLOCKS; do for table in ${TABLES:-small second outside}; do
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" seed=$((1323561 + SHIFT));;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1323562 + SHIFT));;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" seed=$((1323563 + SHIFT));;
  esac
  f=$O/$table-$k; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  "$M" --file "$FIVE" --others "$others" --helpers "$ASK$FIVE" --leads yes --part two --from 1 --to 1 --first $((k * SIZE)) --hands "$SIZE" --draws 1000 --seed "$seed" --threads 4 \
    --bot "over:$THINKS@$FIVE" --also "$ALSO" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && echo "$(date -u +%FT%TZ) $table block $k: $(($(date +%s) - at)) s" >> "$O/steps.txt" || echo "$(date -u +%FT%TZ) $table block $k DIED" >> "$O/steps.txt"
done; done
