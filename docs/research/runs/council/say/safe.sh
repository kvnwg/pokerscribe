#!/bin/bash
# Step 4 of PLAN.md: what two attackers win from five open councils after somebody acted weak, with the plain average and with the picked say. Goes on after a stop.
#   WRONG=DIR SAY='between=X&keep=X' bash safe.sh LAB PROGRAMS OUT ACTS SLOTS      ACTS: how he acts, small:1 (the cheapest way) or learned (like a kind of model of ours)
# Both councils get the same notes and the same deals. Seeds: acting 1318541, the strikes' deals 1318542.
set -uo pipefail
L=${1:?}; P=${2:?}; O=${3:?}; acts=${4:?}; slots=${5:?}; T=${THREADS:-4}; D=$(cd "$(dirname "$0")" && pwd)
F="$L/run1/strategy.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"
AVERAGE="salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=GTDRPW&wrong=${WRONG:?}"
O="$O/safe-${acts/:/}"; mkdir -p "$O/strikes"; cd "$O"
log() { echo "$(date -u +%T) $*"; }
[ -s notes_small1.txt ] || { "$P/warm" --file "$F" --council "$AVERAGE&${SAY:?}" --weak $acts --tables 1316627 --seed 1318541 --sessions 40 --hands 5,10,20,40 --write 40 --odds odds_small1.txt --threads "$T" \
  --out notes.part > warm.log 2>&1 && mv notes.part notes_small1.txt; log "acted: $(tail -1 warm.log)"; }
python3 "$D/../room_safety/read.py" choose odds_small1.txt "$slots" > slots_small1.txt
"$P/strike" --file "$F" --council plain --settings fcpa6,trap6 --seed 1318542 --deals 300 --count 40 --threads "$T" --to strikes/plain >> strikes.log 2>&1; log "plain files"
for slot in $(seq 0 $((slots - 1))); do for who in "average $AVERAGE" "say $AVERAGE&$SAY"; do
  "$P/strike" --file "$F" --council "${who#* }" --notes notes_small1.txt --slots slots_small1.txt --settings fcpa6,trap6 --seed 1318542 --deals 300 --first $slot --count 1 --threads "$T" \
    --to strikes/${who%% *} >> strikes.log 2>&1; log "slot $slot ${who%% *}"
done; done
