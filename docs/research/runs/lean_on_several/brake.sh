#!/bin/bash
# The rows of BRAKE.md, or with SET=inside those of INSIDE.md, with SET=more those of MORE_LEAN.md, all on the same rivers: brake.sh TRUTH OUT [HANDS FIRST TABLES]. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). A block of 5,000 hands that is there isn't played again.
set -u
M=$1 O=$2 HANDS=${3:-20000} FIRST=${4:-0} TABLES=${5:-"outside second small"} A=$HOME/abstraction B=$HOME/bots SHIFT=${SHIFT:-0}; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
BARE="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2" THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FOUR=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do FOUR="$FOUR&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done
case ${SET:-brake} in
  brake) ALSO=("over:$THINKS&lean=0.5$FOUR@$FIVE" "over:$THINKS&lean=0.5&lean-known=0$FOUR@$FIVE" "over:$THINKS&only=raises&lean=0.5$FOUR@$FIVE" "over:$THINKS&lean=0.75&lean-known=0$FOUR@$FIVE");;
  inside) ALSO=("over:$THINKS&lean=0.5$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.5$FOUR@$FIVE" "over:$THINKS&inside=river&only=raises&lean=0.5$FOUR@$FIVE" "over:$THINKS&inside=river@$FIVE");;
  more) ALSO=("over:$THINKS&inside=river&lean=0.65$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.75$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.9$FOUR@$FIVE");;
  *) echo "SET is brake, inside or more"; exit 2;;
esac
for ((h = FIRST; h < FIRST + HANDS; h += ${BLOCK:-5000})); do for table in $TABLES; do
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" seed=$((1322921 + SHIFT));;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1322922 + SHIFT));;
    thinks) others="over:$BARE@blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1322924 + SHIFT));;      # THINKING_STRANGER.md
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" seed=$((1322923 + SHIFT));;
  esac
  f=$O/$table-$h; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  nice -n 5 "$M" attack "over:$THINKS@$FIVE" "strong:$others" "$seed" $((h / ${EACH:-1000})) $((${BLOCK:-5000} / ${EACH:-1000})) "${EACH:-1000}" "${THREADS:-4}" also "${ALSO[@]}" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" \
    || { echo "$(date -u +%FT%TZ) $table $h FAILED" >> "$O/steps.txt"; continue; }
  echo "$(date -u +%FT%TZ) $table from $h: $(($(date +%s) - at)) s" >> "$O/steps.txt"
done; done
echo "$(date -u +%FT%TZ) ALL THERE" >> "$O/steps.txt"
