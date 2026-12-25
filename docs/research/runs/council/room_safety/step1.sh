#!/bin/bash
# Step 1 of README.md: what five open councils lose a hand, today's and the new one, to two attackers. The same command goes on after a stop.
#   FILE=mwi.bps TABLES=k60 OUT=folder BIN=target/release [FIRST=0] [ONLY=today] bash step1.sh
# NAME=plcp:B.plcp?tables=... instead of FILE and TABLES: the outside bot's small file
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; mkdir -p "${OUT:?}/strikes"; cd "$OUT"; X="${BIN:?}/examples"; k=${FIRST:-0}
F="${NAME:-${FILE:-}?tables=${TABLES:-}&read=never-all-in+near-all-in&map=1}"; O='salt=1&home=seat&pays=0.06&credit=7.5'; NEW="$O&agree=off"; ACTS=$NEW; [ "${ONLY:-}" = today ] && ACTS=$O
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
[ -s notes_small1.txt ] || { "$X/warm" --file "$F" --council "$ACTS" --weak small:1 --tables 1316627 --seed 1317941 --sessions 40 --hands 5,10,20,40 --write 40 --odds odds_small1.txt --threads $T --out notes.part > warm.log 2>&1 \
  && mv notes.part notes_small1.txt; log "acted weak"; }
python3 "$D/read.py" choose odds_small1.txt 16 > slots_small1.txt
"$X/strike" --file "$F" --council plain --settings fcpa6,trap6 --seed 1317942 --deals 300 --count 40 --threads $T --to strikes/plain >> strikes.log 2>&1; log "plain files"
for slot in $(seq $k $((k + 7))); do for who in "today $O" "average $NEW"; do [ "${ONLY:-${who%% *}}" = "${who%% *}" ] || continue
  "$X/strike" --file "$F" --council "${who#* }" --notes notes_small1.txt --slots slots_small1.txt --settings fcpa6,trap6 --seed 1317942 --deals 300 --first $slot --count 1 --threads $T --to strikes/${who%% *} >> strikes.log 2>&1; log "slot $slot ${who%% *}"
done; done
log "step 1 ended at slot $((k + 7))"
