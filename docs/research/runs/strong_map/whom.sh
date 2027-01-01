#!/bin/bash
# The rows of WHOM.md: whom.sh STRONG_MAP FAMILIES OUT [SIZE BLOCKS SEED-SHIFT SESSIONS]. TABLES="small": only these; LIKE=no: without whom they look like (for one block on another machine, ../queue/jobs/rivers.sh). The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). What is there isn't played again.
set -eu
M=$1 F=$2 O=$3 SIZE=${4:-40000} BLOCKS=${5:-"0 1 2 3"} SHIFT=${6:-0} SESSIONS=${7:-40} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
lean() { echo "over:$THINKS&lean=0.5$1&lean-streets=river@$FIVE"; }
MODELS= ALL= EACH="$(lean "")"
for x in near:k60n elder:k60e other:k40o coarse:k12c; do f="$B/${x%:*}/small.bps?tables=$A/${x#*:}"; MODELS="${MODELS}blueprint:$f&$T;" ALL="$ALL&lean-on=$f" EACH="$EACH;$(lean "&lean-on=$f")"; done
sits() {
  case $1 in
    outside) others="plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" n=1;;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" n=2;;
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" n=3;;
  esac
}
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
TABLES=${TABLES:-small second outside}
for table in $([ "${LIKE:-yes}" = no ] || echo "$TABLES"); do sits $table; f=$O/like-$table
  [ -s "$f.jsonl" ] || { at=$(date +%s); "$F" --file "$FIVE" --others "$others" --models "$MODELS$FIVE;$others" --seed $((1322763 + n + SHIFT)) --sessions "$SESSIONS" --threads 4 > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl"; say "whom $table looks like: $(($(date +%s) - at)) s"; }
done
for k in $BLOCKS; do for table in $TABLES; do sits $table; f=$O/$table-$k; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  "$M" --file "$FIVE" --others "$others" --helpers "" --part two --from 3 --first $((k * SIZE)) --hands "$SIZE" --draws 1000 --seed $((1322760 + n + SHIFT)) --leads yes --threads 4 \
    --bot "over:$THINKS@$FIVE" --also "$EACH;$(lean "$ALL")" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "$table block $k: $(($(date +%s) - at)) s" || say "$table block $k DIED"
done; done
say "THROUGH: $(ls "$O"/*.jsonl | wc -l) of $((3 + 3 * $(echo $BLOCKS | wc -w))) files"
