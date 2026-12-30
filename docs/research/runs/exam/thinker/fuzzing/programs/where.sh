#!/bin/bash
# The hands of round 2 against our own file once more, with every decision written down (../MEND.md, part 1): bash where.sh OUT.jsonl. The environment as for play.sh. About 25 thread minutes.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); LIST=$(cat $HERE/habits.txt $HERE/together.txt)
ours="patched:blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1|$MEND?from=1.6"
arms=""; for n in 080 047 005 100 124 t-ours; do rule=$(awk -F'\t' -v n="$n" '$1==n{print $2}' <<< "$LIST"); [[ $rule == *=* ]] || rule="on=$rule"; arms="$arms,free:trick:$rule:$ours"; done
"$BIN/forks" --plain "$ours" --arms "${arms#,}" --table strong:same --seed 1321345 --hands 500 --count 120 --pairs 100 --ways own,all --each no --detail 1 --threads "${T:-4}" > "$1.part" && mv "$1.part" "$1"
python3 $HERE/programs/where.py "$1" 080,047,005,100,124,t-ours $HERE/rows/round-2
