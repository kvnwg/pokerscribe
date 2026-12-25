#!/bin/bash
# more.sh : the pilot's two later trainings (plain, e = 0.01 and 0.005) and their judging. $0. Goes on where it stopped.
set -uo pipefail
cd /root/tr; O=pilot; B=/root/tremble-target/release; SEC=${SEC:-720}; EXPECTED=9000000
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
N=$(python3 -I -c "import json;print(json.loads(open('$O/e0.txt').readline())['rounds'])")
i=1318052; for a in p01:0.01 p005:0.005; do IFS=: read name e <<< "$a"
  [ -s $O/$name.txt ] || { $B/examples/tremble_lab mwi20.json $i $e plain $EXPECTED $N $SEC $O/$name > $O/two 2> $O/two.err && mv $O/two $O/$name.txt && log "$name.txt done"; } || { log "$name FAILED: $(tail -c 300 $O/two.err)"; exit 1; }; i=$((i + 1)); done
G=x bash judge.sh $O 1318055 1316699 e0-time p01-time p005-time
