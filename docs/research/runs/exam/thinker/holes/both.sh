#!/bin/bash
# The hole finder on both thinking bots, side by side on the same deals: `full` (the searcher of the deciding test) and D (the same, with known=0.01), on big-tree. $0.
# One command a machine, from the repository's root; the same command goes on after a stop. Nobody reads the rows before the deciding test is out:
#
#   MACHINE=2/3 FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/both.sh
#
# In this order: the gain (50,000 hands a bot), the river (20,000 deals), the turn (2,000 deals). About 53 core hours in all: 4 to 5 hours on three machines. STEPS="river turn": those alone.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1; export SEED=1319745
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p exam --example holes --example forks) || exit 1
export BIN=${BIN:-engine/target/release/examples}
for STEP in ${STEPS:-gain river turn}; do
  case $STEP in gain) export NUMBERS=100 DEALS=500 ;; river) export NUMBERS=80 DEALS=250 ;; turn) export NUMBERS=80 DEALS=25 ;; esac
  for BOT in full D; do
    echo "$(date -u +%T) $STEP $BOT"
    if [ $BOT = D ]; then (unset BOT; NAME=D D=1 bash docs/research/runs/exam/thinker/holes/run.sh $STEP); else (unset BOT; NAME=full bash docs/research/runs/exam/thinker/holes/run.sh $STEP); fi || exit 1
  done
done
echo "$(date -u +%T) done: commit docs/research/runs/exam/thinker/holes/rows/ unread"
