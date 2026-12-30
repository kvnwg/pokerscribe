#!/bin/bash
# Step 1 of README.md: what the 100-blind file does at other stacks. L=folder of train.sh BIN=target/release bash today.sh
set -uo pipefail; cd "$(dirname "$0")"; : "${BIN:?}" "${L:?}"; . ./names.sh; LOOK="$BIN/examples/stack_look $L/o100.bps $L/k30 $READ"
$LOOK --ask "$(thinker o100)" < hands.txt > ../results/today.txt
[ -s ../results/today-counts.txt ] || for s in 25 50 75 100 150 200 300 20,35,50,70,85,95,100,100,100,105,115,130,160,200,250; do echo "$s $($LOOK $s 100000 1320773)"; done > ../results/today-counts.txt
