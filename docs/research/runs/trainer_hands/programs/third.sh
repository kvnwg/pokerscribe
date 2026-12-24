#!/bin/bash
# third.sh : after the card tables with 60 groups: the bigger tree's test, then the second six-player trainings of 128 and all hands
cd /root/hands; until grep -q "k60 exit" k60.log; do sleep 2; done
grep -q "k60 exit 0" k60.log || { echo "TREE FAILED: card tables"; exit 1; }
./tree60.sh
[ -e skip-second ] && { echo "$(date -u +%T) SECOND TRAININGS SKIPPED"; exit 0; }
SUFFIX=b ./queue.sh six spec6.json S.bps 2400 1317411 400000 128:1317409 all:1317410
echo "$(date -u +%T) SECOND TRAININGS DONE"
