#!/bin/bash
# The hole finder on the one bot that sits the exam. One word, `full`, `D` or `D2`; $0; one command a machine, from the repository's root. The same command goes on after a stop:
#
#   WORD=D2 MACHINE=2/3 FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/candidate.sh
#
# How much, for one bot, as planned: the river 20,000 deals (about 1,500 spots, 13 core hours), the turn 2,000 deals (about 14 core hours). Together 7 hours on one machine of 4 cores,
# 3 and a half on two, 2 and a half on three. Give every machine its own part: 1/3, 2/3, 3/3 (the reviewer's machine has 1/3). 5 GB of memory.
# First it plays a small spot of practice and refuses to go on if its mark isn't the one below: then the engine, the file or the card groups are others.
# The rows stay unread until all parts of a street are there: candidate.py. The seeds are both.sh's, so what was played there of `full` and `D` counts here and isn't played twice.
# STEPS="gain": what the bot wins among copies of its file too, for a reading before the exam's own row of copies is open. MORE=1: twice as many deals, once, if the limit says "between".
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1; export SEED=1319745
: "${WORD:?full, D or D2}" "${MACHINE:?2/3}" "${FILE:?the strategy file}" "${CARDS:?its card tables}"
case $WORD in full) TURNED="" MARK=1aa816a27fa5 ;; D) TURNED="&known=0.01" MARK=858469766c47 ;; D2) TURNED="&known=0.01&only=raises" MARK=718225b79e99 ;; *) echo "WORD: full, D or D2"; exit 1 ;; esac
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p exam --example holes --example forks) || exit 1
export BIN=${BIN:-engine/target/release/examples}
AT="blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in&map=1"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
SEEN=$("$BIN/holes" look "$FULL$TURNED@$AT" "$AT" river 1319760 0 1 40 1 rare=0.01 | python3 -c 'import hashlib, json, sys; print(hashlib.sha256(json.dumps(json.loads(sys.stdin.readline())["spots"]).encode()).hexdigest()[:12])')
[ "$SEEN" = "$MARK" ] || { echo "WRONG BOT: the mark is $SEEN and must be $MARK. Nothing was played"; exit 1; }
echo "$(date -u +%T) the mark is right: $WORD"
for STEP in ${STEPS:-river turn}; do
  case $STEP in gain) export NUMBERS=100 DEALS=500 ;; river) export NUMBERS=$((80 * (1 + ${MORE:-0}))) DEALS=250 ;; turn) export NUMBERS=$((80 * (1 + ${MORE:-0}))) DEALS=25 ;; *) echo "STEPS: river, turn, gain"; exit 1 ;; esac
  echo "$(date -u +%T) $STEP $WORD"
  (unset BOT; [ "$WORD" = full ] || export "$WORD=1"; NAME=$WORD bash docs/research/runs/exam/thinker/holes/run.sh "$STEP") || exit 1
done
echo "$(date -u +%T) done: commit docs/research/runs/exam/thinker/holes/rows/$WORD-* unread"
