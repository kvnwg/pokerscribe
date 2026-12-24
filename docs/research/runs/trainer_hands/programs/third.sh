#!/bin/bash
# third.sh : the bigger tree again, with a swap file, then the second trainings of 128 and all hands
cd /root/hands; ./tree.sh || { echo "THE TREE FAILED"; }
swapoff /root/hands/swapfile && rm -f /root/hands/swapfile
SUFFIX=b ./queue.sh six spec6.json S.bps 2400 1317411 400000 128:1317409 all:1317410
echo "$(date -u +%T) SECOND TRAININGS DONE"
