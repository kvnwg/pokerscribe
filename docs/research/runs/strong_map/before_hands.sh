#!/bin/bash
# Whole hands of BEFORE.md: before_hands.sh FORKS OUT [FIRST COUNT SEED-SHIFT]. Our file with the helpers asked before the flop, and nobody thinking, less the file itself, on the same cards (`forks`, the arm's own later moves and all).
# TABLES="small": only these. FORMS="raised on". The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). What is there isn't played again.
set -eu
M=$1 O=$2 FIRST=${3:-0} COUNT=${4:-40} SHIFT=${5:-0} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
ASKED=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do ASKED="$ASKED&adviser-and=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done
ARMS=; for form in ${FORMS:-raised on}; do ARMS="$ARMS${ARMS:+,}free:over:streets=none&adviser=${ASKED#&adviser-and=}&adviser-form=mean&adviser-streets=none&adviser-before=$form&adviser-plays=${PLAYS:-4000}@$FIVE"; done
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
for table in ${TABLES:-second small outside}; do f=$O/hands-$table-$FIRST; [ ! -s "$f.jsonl" ] || continue
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" n=11;;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" n=12;;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" n=13;;
  esac; at=$(date +%s)
  "$M" --plain "$FIVE" --arms "$ARMS" --seed $((1323200 + n + SHIFT)) --table "strong:$others" --first "$FIRST" --count "$COUNT" --hands "${HANDS:-300}" --pairs "${PAIRS:-150}" --ways all --own-parts "${PARTS:-20}" --each no --threads "${THREADS:-4}" \
    > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "$table from $FIRST: $(($(date +%s) - at)) s" || say "$table from $FIRST DIED: $(tail -c 200 "$f.txt" | tr '\n' ' ')"
done
