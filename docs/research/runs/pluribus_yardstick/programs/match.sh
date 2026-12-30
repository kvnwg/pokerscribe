#!/bin/bash
# The matches of ../PLAN.md. $0, one free machine with 4 cores. Every bot is priced against the plain file at its forks (../../exam/thinker/README.md).
#   FORKS=engine/target/release/examples/forks  OUT=folder for the rows  BIG= (and B= for outside and ten): the players by their full names
#   bash match.sh ROW:FIRST:COUNT ...      table numbers of 20 hands. Every piece has a file of its own and is played once: the same command goes on after a stop.
# UNTIL: no new piece after this time. T threads. SEED: practice instead of the row's own seed.
set -uo pipefail
FORKS=${FORKS:?}; OUT=${OUT:?}; BIG=${BIG:?}; mkdir -p "$OUT"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@$BIG"     # ../../search_road/PLAN.md
YARD="free:yardstick:@$BIG"
SMALL="free:yardstick:many=off@$BIG"                                                                                       # the file plays the big pots
TEN="free:yardstick:live=490/32/s200&live-turn=end&stop=0.001&iters=3000/3000/3000&many=3000/3000/3000&before=2000@$BIG"   # ten times the time
row() {
  more=
  case $1 in
    outside)      TABLE="strong:${B:?}"; S=1318932; ARMS="$YARD,$SMALL";;     # the hands of the search match, which plays $FULL on them
    formula)      TABLE=formula; S=1318934; ARMS="$YARD"; more="--players 1316700";;               # these three too
    amateur)      TABLE=amateur; S=1318935; ARMS="$YARD"; more="--players 1316700";;
    learned)      TABLE=learned; S=1318936; ARMS="$YARD"; more="--players 1316700";;
    among-yards)  TABLE="bot:$YARD"; S=1319135; ARMS="$FULL";;
    among-ours)   TABLE="bot:$FULL"; S=1319136; ARMS="$YARD";;
    ten)          TABLE="strong:${B:?}"; S=1319137; ARMS="$YARD,$TEN";;
    *) echo "no row is called $1"; exit 1;;
  esac
}
for piece in "$@"; do
  IFS=: read -r name first count <<< "$piece"; row "$name"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  [ -n "${UNTIL:-}" ] && [ "$(date -u +%FT%TZ)" \> "$UNTIL" ] && { echo "$(date -u +%FT%TZ) stopped by the clock before $piece" | tee -a "$OUT/steps.txt"; break; }
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
  "$FORKS" --plain "$BIG" --arms "$ARMS" --table "$TABLE" --seed "${SEED:-$S}" --hands 20 --first "$first" --count "$count" --pairs 1000 --ways own,all --threads "${T:-4}" $more \
    > "$f.new" 2> "$f.err" && mv "$f.new" "$f" && { grep "^leaves" "$f.err" >> "$OUT/steps.txt"; rm -f "$f.err"; } || { echo "$(date -u +%FT%TZ) $piece FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
