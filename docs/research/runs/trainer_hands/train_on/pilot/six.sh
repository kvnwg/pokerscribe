#!/bin/bash
# six.sh NAME SEED WEAKSEED : one fresh training at six players, 20 card groups, 4 threads, and everything the reading needs from it. $0. Goes on where it stopped.
# X from the old way (one hand a deal), stored as the outside bot's file is; b, c and d from it; then the tables. TABLE.npy: what regrets look like, learned on the pilot's c.
# Settings: X's rounds, M further rounds, K of them the hold, the factor of the old way's real numbers, X's weight in the average.
set -uo pipefail
cd /root/on; N=$1 SEED=$2 WEAK=$3; X=${X:-60000000} M=${M:-5000000} K=${K:-500000} F=${F:-14} W=${W:-0.001}; T=./train_on2 S=spec6.json SH=shape6.csv; O=m6/$N; mkdir -p $O; L=m6/$N/lab; mkdir -p $L
B=/root/hands-target/release; R="read=never-all-in+near-all-in"; STR=/root/hands/S.bps
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
step() { local f=$O/$1; shift; [ -s $f ] && return; "$@" > $L/one 2> $L/one.err && mv $L/one $f && log "$(basename $f) done" || { log "$(basename $f) FAILED: $(tail -c 300 $L/one.err)"; exit 1; }; }
step x.txt $T first $S one $SEED $X $L/x
step stored.txt python3 fillin.py like_b $L/x.bps $L/x.num 0.055 $L/holes.bps $SH
step stored255.txt python3 fillin.py like_b $L/x.bps $L/x.num 0 $L/x255.bps $SH
step c.txt $T first $S 128 $((SEED + 2)) $M $L/c
step hold.txt $T hold $S $L/holes.bps 128 $((SEED + 1)) $K $L/hold.num
if [ -z "${TABLE:-}" ]; then # the pilot: learn the table here, on c, stored in the same way
  step cstored.txt python3 fillin.py like_b $L/c.bps $L/c.num 0.055 $L/choles.bps $SH
  step chold.txt $T hold $S $L/choles.bps 128 $((SEED + 4)) $K $L/chold.num
  [ -s $O/table.npy ] || python3 fillin.py fit $L/choles.bps $L/c.num $L/chold.num $((M / K)) $O/table.npy $SH; TABLE=$O/table.npy
fi
step scaled.txt bash -c "python3 fillin.py scale $L/x.num $F $L/b0.num && echo ok"
step filled.txt python3 fillin.py use $L/holes.bps $L/hold.num $((M / K)) $TABLE $L/d0.num $SH $L/b0.num
step b.txt $T on $S $L/b0.num 128 $((SEED + 3)) $M $W $L/b
step d.txt $T on $S $L/d0.num 128 $((SEED + 3)) $((M - K)) $W $L/d
