#!/bin/bash
# Does trap6 milk the safer council on the outside bot's file? (README.md). $0, one machine. The same command goes on after a stop.
#   B=the small file (../../SMALL.md)  CARDS=its card groups  X=target/release/examples of the build  ROOM=runs/council/room_safety  OUT=folder  bash run.sh
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; ROOM=${ROOM:-$D/../../../council/room_safety}; mkdir -p "${OUT:?}/strikes"; cd "$OUT"
F="plcp:${B:?}?tables=${CARDS:?}"; O='salt=1&home=seat&pays=0.06&credit=7.5'; N=${N:-100}; ACT=${ACT:-1317981}; STRIKE=${STRIKE:-1317982}; ALL=${ALL:-130}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
[ -s notes_small1.txt ] || { "$X/warm" --file "$F" --council "$O" --weak small:1 --tables 1316627 --seed $ACT --sessions $ALL --hands 5,10,20,40 --write $ALL --odds odds_small1.txt --threads $T --out notes.part > warm.log 2>&1 \
  && mv notes.part notes_small1.txt; log "acted weak: $?"; }
[ -s acts_gave.csv ] || { "$X/gifts" --file "$F" --who small:1 --tables 1316627 --seed $ACT --sessions 300 --hands 20 --price 100 --shown 400 --threads $T --out gave.part > gifts.log 2>&1 && mv gave.part acts_gave.csv; log "what it truly gave: $?"; }
python3 "$ROOM/read.py" choose odds_small1.txt $N > slots_small1.txt; log "$(wc -l < slots_small1.txt) sessions with three open councils"
"$X/strike" --file "$F" --council plain --settings fcpa6,trap6 --seed $STRIKE --deals 300 --count $N --threads $T --to strikes/plain >> strikes.log 2>&1; log "plain files: $?"
"$X/strike" --file "$F" --council "$O" --notes notes_small1.txt --slots slots_small1.txt --settings fcpa6,trap6 --seed $STRIKE --deals 300 --count $N --threads $T --to strikes/today >> strikes.log 2>&1; log "strikes: $?"
log ended
