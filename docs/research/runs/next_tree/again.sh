#!/bin/bash
# Once this machine's run.sh has ended: the same script again, with what it learned since (the extra weak tables). What is done is skipped.
#   git pull --no-edit origin claude/next-tree-1 && nohup bash docs/research/runs/next_tree/again.sh 2 >> ~/next-tree.txt 2>&1 &
while pgrep -f next_tree/run.sh > /dev/null; do sleep 20; done
cd "$(dirname "$0")" && M=${1:?the machine} exec bash "$PWD/run.sh"
