#!/bin/bash
# then.sh : after the five trainings: the attackers against today's trainer and the best two, then the four-player table.
cd /root/hands; until ! pgrep -f "\./first.sh" > /dev/null; do sleep 2; done
grep -q "QUEUE six DONE" first.log || { echo "THE FIRST QUEUE DID NOT FINISH"; exit 1; }
python3 -I read_versus.py match six-all-2 six-one-2 six-8-2 six-32-2 six-128-2
best=$(python3 -I read_versus.py match six-all-2 six-8-2 six-32-2 six-128-2 | awk '{print $3, $1}' | sort -rn | head -2 | awk '{print $2}')
echo "$(date -u +%T) attackers: six-one-2" $best
./attack.sh 1317417 six-one-2 $best
echo "$(date -u +%T) attackers done"
./small2.sh  # started by itself at 14:07
echo "$(date -u +%T) ALL DONE"
