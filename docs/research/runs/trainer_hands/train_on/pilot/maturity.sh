#!/bin/bash
# The maturity curve: X and what it becomes after 2.7, 5.4 and 8.1M further rounds, each against the stranger.
cd /root/on; f=""
for n in three-one-4 three-one-2 three-128-4 three-128-2; do f="$f mat/X-$n.bps mat/D-$n-0.001-part1.bps mat/D-$n-0.001-part2.bps mat/D-$n-0.001.bps"; done
JOBS=1 nice -n 19 bash vs.sh 1317618 100000 $f; echo "maturity done"
