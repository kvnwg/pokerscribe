#!/bin/bash
# D and the yardstick face to face, by ../PLAN.md, "D face to face". $0, one free machine with 4 cores; both rows run beside each other, two cores each.
#   FORKS=... BIG=the file's full name OUT=folder  bash d.sh FROM [TO]     the counted hands: table numbers from FROM on, both rows; none is begun after UNTIL
#   the same with "practice" for FROM: one table number a row on the practice seed, compared with d_practice.txt to the last digit
# The same command goes on after a stop: a number that has been written isn't played again.
set -uo pipefail
FORKS=${FORKS:?}; OUT=${OUT:?}; BIG=${BIG:?}; mkdir -p "$OUT"; FROM=${1:?a table number, or practice}; TO=${2:-$((${FROM/practice/0} + 1000))}
D="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$BIG"     # ../../anchored/full/README.md
YARD="free:yardstick:@$BIG"
play() {     # ROW SEED FIRST COUNT MINUTES THREADS FILE
  case $1 in d-among-yards) TABLE="bot:$YARD"; ARMS="$D";; yard-among-d) TABLE="bot:$D"; ARMS="$YARD";; esac
  touch "$7"
  "$FORKS" --plain "$BIG" --arms "$ARMS" --table "$TABLE" --seed "$2" --hands 20 --first "$3" --count "$4" --pairs 1000 --ways own,all --threads "$6" --done "$7" --minutes "$5" >> "$7" 2> "$7.err" \
    || { echo "$(date -u +%FT%TZ) $1 FAILED: $(tail -1 "$7.err" | cut -c1-200)" | tee -a "$OUT/steps.txt"; return 1; }
}
if [ "$FROM" = practice ]; then
  rm -f "$OUT"/practice-*
  play d-among-yards 1319124 0 "${N:-1}" 999 2 "$OUT/practice-d-among-yards.jsonl" & play yard-among-d 1319124 0 "${N:-1}" 999 2 "$OUT/practice-yard-among-d.jsonl" & wait
  exit 0
fi
left=$(( ($(date -u -d "${UNTIL:?}" +%s) - $(date +%s)) / 60 )); ((left > 0)) || { echo "UNTIL is over"; exit 0; }
echo "$(date -u +%FT%TZ) both rows from $FROM, $left minutes" | tee -a "$OUT/steps.txt"
play d-among-yards 1319141 "$FROM" $((TO - FROM)) $left 2 "$OUT/d-among-yards-$FROM.jsonl" & a=$!
play yard-among-d 1319142 "$FROM" $((TO - FROM)) $left 2 "$OUT/yard-among-d-$FROM.jsonl" & b=$!
wait $a; x=$?; wait $b; y=$?
echo "$(date -u +%FT%TZ) done: $(wc -l < "$OUT/d-among-yards-$FROM.jsonl") and $(wc -l < "$OUT/yard-among-d-$FROM.jsonl") table numbers" | tee -a "$OUT/steps.txt"
exit $((x + y))
