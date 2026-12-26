#!/bin/bash
# The hole finder on one free machine of several: $0, 4 cores, 15 GB of memory. From the repository's root, on a commit that has both this folder and the searcher
# under judgement (claude/exam-thinker-1, or main once it is merged):
#
#   MACHINE=3/10 SEED=... FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/run.sh river
#
# river: 80,000 deals in 80 table numbers; turn: 24,000 deals in 240 table numbers, after the river. gain: what the bot wins more than its file among five copies
# of the file, 200,000 hands in 400 table numbers (the forks), for read.py's --gain. Each machine plays its own table numbers
# and writes one file; the same command goes on after a stop. Commit rows/ unread; read them all together with read.py. SEED: a fresh one, from a registered block.
# BOT=... with NAME=...: another bot (default: the searcher of kit/settings.json). D=1: the searcher that never makes a move which the file makes less than 1 time in 100 (known=0.01). D2=1: the same for its bets and raises alone (only=raises).
# C=1: the one that thinks on the river alone, known=0.01 (it plays as its file before, so it needs no `gain`). C5=1: the same with 5% of "any hand" in the place of 20% (blind=0.05). READ=never-all-in+near-all-in+tiny-first: another reading, for the bot and for the file
# at all seats; with tiny-first he may also bet one big blind, the very bet that this reading is about.
# CHECK=1: the known bad bot, `cut2`, made from FILE at the table. PLAIN=1: FILE itself, and beside it FILE with the reading rule `tiny-check` (or BOT); what he wins with each
# size on nobody's menu alone is told too. NUMBERS, DEALS: other sizes. BIN: programs that are built already.
set -uo pipefail
STREET=${1:?river, turn or gain}; : "${MACHINE:?3/10}" "${SEED:?a fresh seed}" "${FILE:?the strategy file}" "${CARDS:?its card tables}"
HERE=docs/research/runs/exam/thinker/holes; K=${MACHINE%/*}; M=${MACHINE#*/}
READ=${READ:-never-all-in+near-all-in}; at() { echo "blueprint:$1?tables=$CARDS&read=$READ${2:-}&map=1"; }
SEARCH="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
case $STREET in
  river) N=${NUMBERS:-80}; HANDS=${DEALS:-1000}; FROM=0; MORE=(rare=0.01) ;;
  turn) N=${NUMBERS:-240}; HANDS=${DEALS:-100}; FROM=1000; MORE=(rivers=4 rare=0.01) ;;
  gain) N=${NUMBERS:-400}; HANDS=${DEALS:-500}; FROM=2000; MORE=() ;;
  *) echo "river, turn or gain"; exit 1 ;;
esac
[ -z "${D:-}" ] || { NAME=${NAME:-D}; SEARCH="$SEARCH&known=0.01"; }
[ -z "${D2:-}" ] || { NAME=${NAME:-D2}; SEARCH="$SEARCH&known=0.01&only=raises"; }
[ -z "${C:-}" ] || { NAME=${NAME:-C}; SEARCH="over:streets=river&blind=0.2&known=0.01"; }
[ -z "${C5:-}" ] || { NAME=${NAME:-C5}; SEARCH="over:streets=river&blind=0.05&known=0.01"; }
case $STREET:$READ in river:*tiny-first* | turn:*tiny-first*) [ -n "${PLAIN:-}" ] || MORE+=(odd=1bb,1/3,0.6,1.25,2) ;; esac
[ -z "${CHECK:-}" ] || { NAME=${NAME:-cut2}; BOT="cut2:0.1:$(at "$FILE")"; }
[ -z "${PLAIN:-}" ] || { NAME=${NAME:-tiny-check}; BOT=${BOT:-$(at "$FILE" +tiny-check)}; MORE+=(odd=1bb,min,1/4,1/3,1/2,0.6,1,1.25,2,2.5,4,99 each=yes); }
NAME=${NAME:-thinker}; BOT=${BOT:-$SEARCH@$(at "$FILE")}
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p exam --example holes --example forks) || exit 1
BIN=${BIN:-engine/target/release/examples}; P=$BIN/holes; mkdir -p $HERE/rows
if [ $STREET = gain ]; then
  # Two or more machines: each its own stretch of table numbers. A stop costs the stretch.
  FIRST=$(((K - 1) * N / M)); COUNT=$((K * N / M - FIRST)); OUT=$HERE/rows/$NAME-gain-$K-of-$M.jsonl
  [ ! -s "$OUT" ] || { echo "$OUT is there"; exit; }
  "$BIN/forks" --plain "$(at "$FILE")" --arms "${CHECK:+free:}$BOT" --table strong:same --seed $((SEED + 1)) --hands $HANDS --first $((FROM + FIRST)) --count $COUNT --pairs 300 --ways own,all --whole-from 20 \
    --threads "${THREADS:-4}" > "$OUT.part" && mv "$OUT.part" "$OUT" && echo "$OUT"
  exit
fi
OUT=$HERE/rows/$NAME-$STREET-$K-of-$M.jsonl; touch "$OUT"
# A line cut off by a stop is played again.
python3 - "$OUT" <<'EOP'
import json, sys
def whole(line):
    try: return line.endswith("\n") and "spots" in json.loads(line)
    except ValueError: return False
lines = [x for x in open(sys.argv[1]) if whole(x)]
open(sys.argv[1], "w").writelines(lines)
EOP
$P look "$BOT" "$(at "$FILE")" $STREET $SEED $((FROM + K - 1)) $(((N - K) / M + 1)) $HANDS "${THREADS:-4}" step=$M but="$OUT" "${MORE[@]}" >> "$OUT" || exit 1
echo "$(wc -l < "$OUT") of $(((N - K) / M + 1)) table numbers: $OUT"
