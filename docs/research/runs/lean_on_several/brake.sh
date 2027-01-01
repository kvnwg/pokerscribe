#!/bin/bash
# The rows of BRAKE.md, or with SET=inside those of INSIDE.md, with SET=more those of MORE_LEAN.md, with SET=free, thinker or weak those of FREE.md, with SET=equal those of KNOWN.md, with SET=mend those of BY_HAND.md's mends; the strong tables of all sets on the same rivers: brake.sh TRUTH OUT [HANDS FIRST TABLES]. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). A block of 5,000 hands that is there isn't played again.
set -u
M=$1 O=$2 HANDS=${3:-20000} FIRST=${4:-0} TABLES=${5:-"outside second small"} A=$HOME/abstraction B=$HOME/bots SHIFT=${SHIFT:-0}; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
BARE="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2" THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FOUR= ASK=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do FOUR="$FOUR&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}" ASK="$ASK&adviser${ASK:+-and}=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done
case ${SET:-brake} in
  brake) ALSO=("over:$THINKS&lean=0.5$FOUR@$FIVE" "over:$THINKS&lean=0.5&lean-known=0$FOUR@$FIVE" "over:$THINKS&only=raises&lean=0.5$FOUR@$FIVE" "over:$THINKS&lean=0.75&lean-known=0$FOUR@$FIVE");;
  inside) ALSO=("over:$THINKS&lean=0.5$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.5$FOUR@$FIVE" "over:$THINKS&inside=river&only=raises&lean=0.5$FOUR@$FIVE" "over:$THINKS&inside=river@$FIVE");;
  more) ALSO=("over:$THINKS&inside=river&lean=0.65$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.75$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.9$FOUR@$FIVE");;
  free) ALSO=("over:$THINKS&lean=0.65&lean-known=0$FOUR@$FIVE" "over:$THINKS&lean=0.85&lean-known=0$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.75$FOUR@$FIVE");;      # FREE.md, 1
  thinker) ALSO=("over:$THINKS&lean=0.5$FOUR@$FIVE" "over:$THINKS&lean=0.5&lean-known=0$FOUR@$FIVE" "over:$THINKS&lean=0.65&lean-known=0$FOUR@$FIVE" "over:$THINKS&lean=0.75&lean-known=0$FOUR@$FIVE");;      # 2
  weak) ALSO=("over:$THINKS&lean=0.5$FOUR@$FIVE" "over:$THINKS&lean=0.5&lean-known=0$FOUR@$FIVE" "over:$THINKS&lean=0.75&lean-known=0$FOUR@$FIVE" "over:$THINKS&inside=river&lean=0.75$FOUR@$FIVE");;      # 3
  equal) F="over:$THINKS&lean=0.5$FOUR" N="over:$THINKS&lean=0.5&lean-known=0$FOUR"      # KNOWN.md: f, which has the brake; half the trust without it; that, and of its mixed moves the one that wins the most from the books is made, from 1 or 10 in 100 on; the same over three quarters of the trust; and the first again by the adviser's own sums
    ALSO=("$F@$FIVE" "$N@$FIVE" "$N&lean-pick=0.01@$FIVE" "$N&lean-pick=0.1@$FIVE" "${N/lean=0.5/lean=0.75}&lean-pick=0.01@$FIVE" "$N$ASK&adviser-form=mean&adviser-streets=river&adviser-exact=on&adviser-among=0.01@$FIVE");;
  mend) N="over:$THINKS&lean=0.75&lean-known=0$FOUR"      # BY_HAND.md's two mends on the river: three quarters of the trust without the brake; where it says nothing today's thinking answers; and without the moves under 5, 10 and 20 in 100
    ALSO=("$N@$FIVE" "$N&lean-blank=today@$FIVE" "$N&lean-blank=today&lean-least=0.05@$FIVE" "$N&lean-blank=today&lean-least=0.1@$FIVE" "$N&lean-blank=today&lean-least=0.2@$FIVE");;
  *) echo "SET is brake, inside, more, free, thinker, weak, equal or mend"; exit 2;;
esac
for ((h = FIRST; h < FIRST + HANDS; h += ${BLOCK:-5000})); do for table in $TABLES; do
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" seed=$((1322921 + SHIFT));;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1322922 + SHIFT));;
    thinks) others="over:$BARE@blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" seed=$((1322924 + SHIFT));;      # THINKING_STRANGER.md
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" seed=$((1322923 + SHIFT));;
    formula) others= seed=$((1323441 + SHIFT));;      # FREE.md, 3: weak players of the tuning range, drawn by PEOPLE
    amateur) others= seed=$((1323442 + SHIFT));;
    learned) others= seed=$((1323443 + SHIFT));;
  esac
  WHAT=(attack) AT="strong:$others"; [ -n "$others" ] || WHAT=() AT="$table:${PEOPLE:-1316690}"      # from weak players only what we win; nobody of them attacks
  f=$O/$table-$h; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  nice -n 5 "$M" "${WHAT[@]}" "over:$THINKS@$FIVE" "$AT" "$seed" $((h / ${EACH:-1000})) $((${BLOCK:-5000} / ${EACH:-1000})) "${EACH:-1000}" "${THREADS:-4}" also "${ALSO[@]}" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" \
    || { echo "$(date -u +%FT%TZ) $table $h FAILED" >> "$O/steps.txt"; continue; }
  echo "$(date -u +%FT%TZ) $table from $h: $(($(date +%s) - at)) s" >> "$O/steps.txt"
done; done
echo "$(date -u +%FT%TZ) ALL THERE" >> "$O/steps.txt"
