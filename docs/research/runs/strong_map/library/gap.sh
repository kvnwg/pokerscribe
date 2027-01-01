#!/bin/bash
# The rows of GAP.md: gap.sh FORKS OUT SESSIONS [FIRST SEED-SHIFT]. What `big-tree` wins less than `five` in the same chair, among five of each of nine files. TABLES="small near": only these. $0.
# FORKS: the example `forks` of the crate `exam`. Needs the files of the library (library.sh) and the usual ones in ~/bots and ~/abstraction. A table that is there isn't played again.
set -eu
X=$1 O=$2 N=$3 FIRST=${4:-0} SHIFT=${5:-0}; A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
S="read=never-all-in+near-all-in&map=1"      # as both files sat in the fourth exam, without the mend for very big raises
of() { echo "blueprint:$B/$1?tables=$A/$2&$S"; }
NAMES=(small second big-tree elder near coarse careful caller quick)      # the first four don't know big re-raises, the next four do, quick knows one
declare -A FILE=([small]=stranger/strategy.bps [second]=second/strategy.bps [big-tree]=big-tree/strategy.bps [elder]=elder/small.bps [near]=near/small.bps [coarse]=coarse/small.bps [careful]=lib-careful/small.bps [caller]=lib-caller/small.bps [quick]=lib-quick/small.bps)
declare -A CARDS=([small]=k10 [second]=k200-second [big-tree]=k200 [elder]=k60e [near]=k60n [coarse]=k12c [careful]=lib-careful [caller]=lib-caller [quick]=lib-quick)
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
for i in "${!NAMES[@]}"; do t=${NAMES[$i]}; [[ " ${TABLES:-${NAMES[*]}} " == *" $t "* ]] || continue; f=$O/$t-$FIRST; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
  "$X" --plain "$(of five/strategy.bps k200)" --arms "free:$(of big-tree/strategy.bps k200)" --table "strong:$(of "${FILE[$t]}" "${CARDS[$t]}")" --seed $((1323261 + i + SHIFT)) --hands 300 --first "$FIRST" --count "$N" \
    --pairs 20 --ways own --threads "${THREADS:-4}" --whole-from 0 --each no --rivers whole --detail 1 > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "$t: $(($(date +%s) - at)) s" || say "$t DIED"
done
say THROUGH
