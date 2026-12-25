#!/bin/bash
# reading.sh NAME CHANCE LEAST : the reading. Four pairs of fresh trainings, one after the other: without a trembling hand, then NAME with CHANCE (LEAST: `plain`, or the corrected form's least weight),
# which writes a file after as many rounds and one after as much time. Each pair is then judged on cards of its own. $0. Goes on where it stopped.
# Seeds: trainings 1,318,060 to 067, matches 1,318,070, 072, 074, 076 (each with the next number for fcpa6), weak kinds 1,316,692 to 695.
set -uo pipefail
cd /root/tr; NAME=$1 CHANCE=$2 LEAST=$3; O=reading; mkdir -p $O; B=/root/tremble-target/release; SEC=${SEC:-720}; EXPECTED=9000000
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
train() { local n=$1 seed=$2; shift 2; [ -s $O/$n.txt ] && return; $B/examples/tremble_lab mwi20.json $seed $1 $2 $EXPECTED $3 $SEC $O/$n > $O/two 2> $O/two.err && mv $O/two $O/$n.txt && log "$n trained" || { log "$n FAILED: $(tail -c 300 $O/two.err)"; exit 1; }; }
for k in 1 2 3 4; do
  train e0$k $((1318058 + 2 * k)) 0 plain 0
  N=$(python3 -I -c "import json;print(json.loads(open('$O/e0$k.txt').readline())['rounds'])")
  train $NAME$k $((1318059 + 2 * k)) $CHANCE $LEAST $N
done
for k in 1 2 3 4; do
  P=$O/pair$k; mkdir -p $P; for f in e0$k-time $NAME$k-time $NAME$k-rounds; do for x in bps marks; do ln -sf ../$f.$x $P/$f.$x; done; done
  NO_ATTACK="$NAME$k-rounds" DUEL=200000 bash judge.sh $P $((1318068 + 2 * k)) $((1316691 + k)) e0$k-time $NAME$k-time $NAME$k-rounds || exit 1
done
log "reading measured"
