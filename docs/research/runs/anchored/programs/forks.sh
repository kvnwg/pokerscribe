#!/bin/bash
# The quick thinker and today's river search, or a chosen setting, priced at their forks (../../exam/thinker/README.md). $0, 4 cores.
#   source files.sh first (BIG, B, O), then: OUT=folder ARMS="think river" bash forks.sh TABLE:SEED:FIRST:COUNT ...
# TABLE: as in rivers.sh, or fcpa6 and wide-t (the attacker alone against five of the bot). An arm: think, river, or options as in rivers.sh. HANDS a number, PAIRS of play-outs.
set -uo pipefail
OUT=${OUT:?}; ARMS=${ARMS:?}; T=${T:-4}; FORKS=${FORKS:?}; mkdir -p "$OUT"
arms=; for a in $ARMS; do case $a in
  think) x="player:think:${BIG#blueprint:}";; river) x="over:streets=river&blind=0.2@$BIG";;
  *noblind*) x="over:streets=river&${a/&noblind/}@$BIG";; *blind=*) x="over:streets=river&$a@$BIG";; *) x="over:streets=river&blind=0.2&$a@$BIG";;
esac; arms+="${arms:+,}$x"; done
for piece in "$@"; do
  IFS=: read -r name seed first count <<< "$piece"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  more=()
  case $name in
    outside) table="strong:${B:?}";; stranger) table="strong:${O:?}";; copies) table=strong:same;;
    formula | amateur | learned) table=$name; more=(--players 1316700);; fcpa6 | wide-t) table=$name;; *) echo "no table is called $name"; exit 1;;
  esac
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
  "$FORKS" --plain "$BIG" --arms "$arms" --table "$table" --seed "$seed" --first "$first" --count "$count" --hands "${HANDS:-1000}" --pairs "${PAIRS:-300}" --ways "${WAYS:-all}" --threads "$T" \
    --detail 1 "${more[@]}" > "$f.new" 2> "$f.err" && mv "$f.new" "$f" && rm -f "$f.err" || { echo "$(date -u +%FT%TZ) $piece FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$ARMS" > "$OUT/arms.txt"; echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
