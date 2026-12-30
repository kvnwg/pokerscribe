#!/bin/bash
# Habits written by machine against five of somebody (../README.md). $0. From anywhere:
#
#   AGAINST=ours|honest|second|small SEED=... HANDS=500 COUNT=20 OUT=rows/round-1 bash play.sh [NUMBERS OF HABITS, or a file with one number a line; without: all]
#
# FILE, MEND, CARDS: our file, its mend for big raises, its 200 card groups; SECOND and SMALL: the strangers' files, SECOND_CARDS and SMALL_CARDS their card groups; BIN: where `forks`
# is. Everybody plays from the first card on; what a habit wins is what it wins MORE than our own file would in the same chair (engine/crates/exam/src/forks.rs). Sixty habits to
# a program: a block that is there isn't played again. FIRST: the first table number.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
: "${AGAINST:?ours, second or small}" "${SEED:?the cards}" "${COUNT:?table numbers}" "${OUT:?a folder}" "${BIN:?where forks is}"
: "${FILE:?our file}" "${MEND:?its mend}" "${CARDS:?its card groups}"
HANDS=${HANDS:-500} FIRST=${FIRST:-0} T=${T:-4} BLOCK=${BLOCK:-60}
LIST=$(cat $HERE/habits.txt $HERE/known.txt $HERE/together.txt 2> /dev/null)
ours="patched:blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1|$MEND?from=1.6"
case $AGAINST in
  ours) table="strong:same";;
  honest) table="strong:${ours/tiny-first/small-bets}";; # our own file, but it folds to every small bet only as often as its price asks
  second) table="strong:blueprint:${SECOND:?}?tables=${SECOND_CARDS:?}&read=never-all-in+near-all-in&map=1";;
  small) table="strong:blueprint:${SMALL:?}?tables=${SMALL_CARDS:?}&read=never-all-in+near-all-in&map=1";;
  *) echo "AGAINST: ours, honest, second or small" >&2; exit 1;;
esac
if [ $# = 1 ] && [ -f "$1" ]; then mapfile -t WHICH < "$1"; elif [ $# -gt 0 ]; then WHICH=("$@"); else mapfile -t WHICH < <(cat $HERE/habits.txt $HERE/known.txt | cut -f1); fi
mkdir -p "$OUT"
for ((at = 0; at < ${#WHICH[@]}; at += BLOCK)); do
  some=("${WHICH[@]:at:BLOCK}"); arms=""
  for n in "${some[@]}"; do rule=$(awk -F'\t' -v n="$n" '$1==n{print $2}' <<< "$LIST"); [ -n "$rule" ] || { echo "no habit $n" >&2; exit 1; }; [[ $rule == *=* ]] || rule="on=$rule"; arms="$arms,free:trick:$rule:$ours"; done
  to="$OUT/$AGAINST-$(printf %03d $FIRST)-$(printf %03d $((at / BLOCK))).jsonl"
  [ -s "$to" ] && continue
  { printf '{"against": "%s", "seed": %s, "hands": %s, "habits": [%s]}\n' "$AGAINST" "$SEED" "$HANDS" "$(printf '"%s",' "${some[@]}" | sed 's/,$//')"
    "$BIN/forks" --plain "$ours" --arms "${arms#,}" --table "$table" --seed "$SEED" --hands "$HANDS" --first "$FIRST" --count "$COUNT" --pairs "${PAIRS:-100}" --ways own,all --each no --threads "$T" 2> "$to.err"
  } > "$to.part" && mv "$to.part" "$to" && rm -f "$to.err" || { echo "FAILED $to" >&2; exit 1; }
  echo "$(date -u +%FT%TZ) $to"
done
