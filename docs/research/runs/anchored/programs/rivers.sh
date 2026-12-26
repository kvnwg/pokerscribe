#!/bin/bash
# Rivers of two, worked out exactly over all hands of both (exam::truth), for the file, today's search and candidates on the same rivers. $0, 4 cores.
#   source files.sh first (BIG, B, O), then: OUT=folder ARMS="step=1 anchor=1 ..." bash rivers.sh TABLE:SEED:FIRST:COUNT ...
# TABLE: outside, stranger, copies, formula, amateur, learned. An arm is what an over: name has beside streets=river; blind=0.2 is added unless it names a blind share or
# says noblind. TOLD="known=0.01 ...": the same, but given the other's real chances of every hand (only to explain). Each piece has its own file and is played once: the same command goes on after a stop.
set -uo pipefail
OUT=${OUT:?}; ARMS=${ARMS:?}; T=${T:-4}; TRUTH=${TRUTH:?}; mkdir -p "$OUT"
also=(); for a in $ARMS; do case $a in *noblind*) also+=("streets=river&${a/&noblind/}");; *blind=*) also+=("streets=river&$a");; *) also+=("streets=river&blind=0.2&$a");; esac; done
told=(); for a in ${TOLD:-}; do told+=("streets=river&$a"); done; [ ${#told[@]} = 0 ] || told=(told "${told[@]}")
for piece in "$@"; do
  IFS=: read -r name seed first count <<< "$piece"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  case $name in
    outside) table="strong:${B:?}";; stranger) table="strong:${O:?}";; copies) table=strong:same;;
    formula | amateur | learned) table="$name:1316700";; *) echo "no table is called $name"; exit 1;;
  esac
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
  "$TRUTH" "over:streets=river&blind=0.2@${BIG:?}" "$table" "$seed" "$first" "$count" "${HANDS:-30}" "$T" also "${also[@]}" "${told[@]}" > "$f.new" 2> "$f.err" \
    && mv "$f.new" "$f" && rm -f "$f.err" || { echo "$(date -u +%FT%TZ) $piece FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$ARMS$(for a in ${TOLD:-}; do echo -n " told&$a"; done)" > "$OUT/arms.txt"; echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
