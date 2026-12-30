#!/bin/bash
# schools.sh WORK [SCHOOL...]: the small files of README.md, b, trained here. $0, 4 cores, about 4 hours for all six. WORK: a folder outside the repository. Goes on where it stopped, but a training begins anew.
# The file is made small (`blueprint small make`). MINUTES_EACH: another time for each, to try this out. Two calls for one school: the second waits for the first.
set -uo pipefail
W=${1:?}; shift; ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); B=${BIN:-$ROOT/engine/target/release}; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/log"; }
# name | tree | card groups | how they are sorted | seed of the groups | seed of the training | rounds expected in an hour, which set the discounts | minutes
SCHOOLS="schoolA|third|40|--river-feature equity --turn-histogram equity|1321101|1321104|45000000|45
schoolB|between|60||1321102|1321105|25000000|45
schoolC|mwi-s|20|--river-feature equity --turn-histogram equity|1321103|1321106|30000000|30
schoolD|loose|20||1321117|1321120|30000000|30
schoolE|steep|20|--river-feature equity --turn-histogram equity|1321118|1321121|45000000|20
schoolF|potty|20||1321119|1321122|45000000|20"
one() {
  IFS='|' read -r name tree groups sorted cards seed rounds minutes <<< "$1"; local k=$W/k-$name
  exec 8> "$W/$name.lock"; flock 8; [ -s "$W/$name.small" ] && return; minutes=${MINUTES_EACH:-$minutes}
  # Cards made for another number of groups are made anew. (schoolB asks for 34 GB at once and touches about 12 of them: free.sh lets it.)
  [ ! -s "$k/done" ] || grep -q "\"buckets_asked\":$groups," "$k/build_log.jsonl" || rm -rf "$k"
  [ -s "$k/done" ] || { $B/abstraction-build build --buckets "$groups" $sorted --seed "$cards" --threads 4 --out "$k" > "$k.txt" 2>&1 && echo 1 > "$k/done" || { log "CARDS $name FAILED"; exit 1; }; log "cards of $name"; }
  python3 "$ROOT/docs/research/runs/shared_tree/spec.py" "$tree" "$k" "$(dirname "$0")/trees.txt" 4 > "$W/$name.json"
  "$B/examples/practise" "$W/$name.json" "$seed" GTDR 0 "$((rounds * minutes / 60))" 0 $((60 * minutes)) "$W/$name" > "$W/$name-train.txt" 2>&1 || { log "TRAINING $name FAILED: $(tail -c 300 "$W/$name-train.txt")"; exit 1; }
  rm -f "$W/$name.small"; "$B/blueprint" small make "$W/$name-time.bps" "$W/$name.small" >> "$W/$name-small.txt" 2>&1 && rm -f "$W/$name-time.bps" "$W/$name-time.marks" || { log "SMALL $name FAILED: $(tail -c 300 "$W/$name-small.txt")"; exit 1; }
  log "$name: $(stat -c %s "$W/$name.small") bytes"
}
while read -r line; do case " ${*:-schoolA schoolB schoolC schoolD schoolE schoolF} " in *" ${line%%|*} "*) one "$line";; esac; done <<< "$SCHOOLS"
log "THERE: ${*:-all}"
