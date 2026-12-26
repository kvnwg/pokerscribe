#!/bin/bash
# The hole finder on one free machine of several: $0, 4 cores, 15 GB of memory. From the repository's root, on a commit that has both this folder and the searcher
# under judgement (claude/exam-thinker-1, or main once it is merged):
#
#   MACHINE=3/10 SEED=... FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/run.sh river
#
# river: 80,000 deals in 80 table numbers; turn: 24,000 deals in 240 table numbers, after the river. Each machine plays its own table numbers
# and writes one file; the same command goes on after a stop. Commit rows/ unread; read them all together with read.py. SEED: a fresh one, from a registered block.
# BOT=... another bot (default: the searcher of kit/settings.json). NUMBERS, DEALS: other sizes. CHECK=1: the known bad bot instead, `cut2` (made here from FILE).
set -uo pipefail
STREET=${1:?river or turn}; : "${MACHINE:?3/10}" "${SEED:?a fresh seed}" "${FILE:?the strategy file}" "${CARDS:?its card tables}"
HERE=docs/research/runs/exam/thinker/holes; K=${MACHINE%/*}; M=${MACHINE#*/}
READ=${READ:-never-all-in+near-all-in}; at() { echo "blueprint:$1?tables=$CARDS&read=$READ&map=1"; }
SEARCH="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
case $STREET in
  river) N=${NUMBERS:-80}; D=${DEALS:-1000}; FROM=0; MORE=() ;;
  turn) N=${NUMBERS:-240}; D=${DEALS:-100}; FROM=1000; MORE=(rivers=4 odd=none rare=0.01) ;;
  *) echo "river or turn"; exit 1 ;;
esac
NAME=${NAME:-thinker}; BOT=${BOT:-$SEARCH@$(at "$FILE")}
(cd engine && cargo build --release -p exam --example holes) || exit 1
P=engine/target/release/examples/holes; mkdir -p $HERE/rows
if [ -n "${CHECK:-}" ]; then
  NAME=cut2; BAD=$(dirname "$FILE")/cut2.bps
  [ -s "$BAD" ] || $P cut "$FILE" "$BAD.part" 0.1 && { [ -s "$BAD" ] || mv "$BAD.part" "$BAD"; }
  BOT=$(at "$BAD")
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
$P look "$BOT" "$(at "$FILE")" $STREET $SEED $((FROM + K - 1)) $(((N - K) / M + 1)) $D "${THREADS:-4}" step=$M but="$OUT" "${MORE[@]}" >> "$OUT" || exit 1
echo "$(wc -l < "$OUT") of $(((N - K) / M + 1)) table numbers: $OUT"
