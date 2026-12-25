#!/bin/bash
# pilot.sh : the pilot's five trainings, one after the other on 4 threads, then every judge on the same cards. $0. Goes on where it stopped.
# Needs in /root/tr: mwi20.json (the spec), S.bps (the stranger, card tables k20s); the programs built with marks.patch and tremble_lab.rs in /root/tremble-target.
set -uo pipefail
cd /root/tr; O=pilot; mkdir -p $O; B=/root/tremble-target/release; SEC=${SEC:-720}; EXPECTED=9000000; R="read=never-all-in+near-all-in"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
step() { local f=$O/$1; shift; [ -s $f ] && return; "$@" > $O/one 2> $O/one.err && mv $O/one $f && { grep -h marks $O/one.err >> $O/seen.txt; log "$(basename $f) done"; } || { log "$(basename $f) FAILED: $(tail -c 300 $O/one.err)"; exit 1; }; }
step e0.txt $B/examples/tremble_lab mwi20.json 1318047 0 plain $EXPECTED 0 $SEC $O/e0
N=$(python3 -I -c "import json;print(json.loads(open('$O/e0.txt').readline())['rounds'])")
i=1318048; for a in c05:0.05:0.1 p05:0.05:plain c02:0.02:0.1 p02:0.02:plain; do IFS=: read name e least <<< "$a"
  step $name.txt $B/examples/tremble_lab mwi20.json $i $e $least $EXPECTED $N $SEC $O/$name; i=$((i + 1)); done
log "trained"
bash judge.sh $O 1318055 1316699 e0-time c05-time c05-rounds p05-time p05-rounds c02-time c02-rounds p02-time p02-rounds
