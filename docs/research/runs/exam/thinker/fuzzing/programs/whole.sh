#!/bin/bash
# Habits alone among five of the whole best bot of 30 December 2026: council, mend and thinking (../README.md, point 5 of how it is read). $0.
#   SEED=... HANDS=500 COUNT=40 OUT=rows/whole bash whole.sh NUMBERS OF HABITS
# FILE, MEND, CARDS and BIN as in play.sh. Every decision that counts is written down too (`--detail 1`, read by where.py); it changes no figure. Each habit gets five bots of its own with their own notes. A number that is there isn't played again.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
: "${SEED:?the cards}" "${COUNT:?table numbers}" "${OUT:?a folder}" "${BIN:?where forks is}" "${FILE:?our file}" "${MEND:?its mend}" "${CARDS:?its card groups}"
HANDS=${HANDS:-500} FIRST=${FIRST:-0} T=${T:-4}
LIST=$(cat $HERE/habits.txt $HERE/known.txt $HERE/together.txt 2> /dev/null)
read="read=never-all-in+near-all-in+tiny-first&map=1"
ours="patched:blueprint:$FILE?tables=$CARDS&$read|$MEND?from=1.6"
council="council:$FILE?tables=$CARDS&$read&patch=$MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
thinks="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$ours"
mkdir -p "$OUT"
for n in "$@"; do
  rule=$(awk -F'\t' -v n="$n" '$1==n{print $2}' <<< "$LIST"); [ -n "$rule" ] || { echo "no habit $n" >&2; exit 1; }
  [[ $rule == *=* ]] || rule="on=$rule"
  to="$OUT/whole-$n-$(printf %03d $FIRST).jsonl"; [ -s "$to" ] && continue
  { printf '{"against": "whole", "seed": %s, "hands": %s, "habits": ["%s"]}\n' "$SEED" "$HANDS" "$n"
    "$BIN/forks" --plain "$ours" --arms "free:trick:$rule:$ours" --table "bot:both:$council|$thinks" --seed "$SEED" --hands "$HANDS" --first "$FIRST" --count "$COUNT" --pairs "${PAIRS:-100}" --ways own,all --each no --detail 1 --threads "$T" 2> "$to.err"
  } > "$to.part" && mv "$to.part" "$to" && rm -f "$to.err" || { echo "FAILED $to" >&2; exit 1; }
  echo "$(date -u +%FT%TZ) $to"
done
