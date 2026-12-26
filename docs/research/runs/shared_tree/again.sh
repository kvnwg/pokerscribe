#!/bin/bash
# Stops this machine's run.sh and starts the newest one. Everything finished stays (build, card tables, download, trained files), and the
# outside bot's download goes on by itself. From the checkout, with the machine's number:
#   git pull --no-rebase --no-edit origin claude/shared-tree-1 && bash docs/research/runs/shared_tree/again.sh 2
M=${1:?the machine, 2 to 4}; cd "$(dirname "$0")/../../../.." || exit 1
pkill -f shared_tree/run.sh; sleep 1; pkill -f examples/hands_lab; sleep 2
M=$M setsid nohup bash docs/research/runs/shared_tree/run.sh >> "$HOME/shared-tree.txt" 2>&1 < /dev/null &
sleep 5; tail -3 "$HOME/shared-tree.txt"
