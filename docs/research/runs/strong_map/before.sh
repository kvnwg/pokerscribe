#!/bin/bash
# The rows of BEFORE.md: before.sh STRONG_MAP OUT [HANDS OFTEN DRAWS SEED-SHIFT]. TABLES="small": only these. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). What is there isn't played again.
set -eu
M=$1 O=$2 HANDS=${3:-2000000} OFTEN=${4:-200} DRAWS=${5:-4000} SHIFT=${6:-0} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
ASKED=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do ASKED="${ASKED}blueprint:$B/${x%:*}/small.bps?tables=$A/${x#*:}&$T;"; done
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
for table in ${TABLES:-outside second small}; do f=$O/before-$table; [ ! -s "$f.jsonl" ] || continue
  case $table in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" n=1;;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" n=2;;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" n=3;;
  esac; at=$(date +%s)
  "$M" --file "$FIVE" --others "$others" --helpers "$ASKED$FIVE" --part before --hands "$HANDS" --often "$OFTEN" --draws "$DRAWS" --seed $((1323200 + n + SHIFT)) --bot "$FIVE" --leads yes --threads "${THREADS:-4}" \
    > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "$table: $(($(date +%s) - at)) s, $(tail -c 300 "$f.txt" | tr '\n' ' ')" || say "$table DIED"
done
