#!/bin/bash
# What each form of the council's account wins at weak tables (ACCOUNT.md), in parts, so that several machines can share them. $0, offline.
#   FILE=mwi.bps TABLES=k60 OUT=folder BIN=target/release BLOCKS="0" bash weak.sh fixed     today's council and V1b as it is, whose words are known
#   ... bash weak.sh forms                                                                 the four new forms; their prices stand in forms.txt here, once the strikes are read
#   OUT=folder TARGET=target bash weak.sh build                                            the program (2 minutes)
#   OUT=folder TARGET=target bash weak.sh train                                            a lab file like ours where there is none: 50 minutes on 4 cores, 7 GB of disk
#   KINDS="folk formula" ...                                                               only these kinds, if two machines share a block
# A block is 40 sessions of 300 hands at each of the five kinds of table, cards and players the same for all forms. The same command goes on after a stop.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); T=${T:-4}; mkdir -p "${OUT:?}/weak"; cd "$OUT"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a weak-steps.txt; }
O='salt=1&home=seat'; V='credit=7.5&agree=off&bluffs=agree'
case "${1:?}" in
build)
  (cd "$ROOT/engine" && CARGO_TARGET_DIR="${TARGET:?}" cargo build --release -p council --example room) && log "built from $(git -C "$ROOT" rev-parse --short HEAD)";;
train)
  X="$ROOT/engine/crates/blueprint/examples/hands_lab.rs"; mkdir -p "$(dirname "$X")"; cp "$ROOT/docs/research/runs/trainer_hands/programs/hands_lab.rs" "$X"
  (cd "$ROOT/engine" && CARGO_TARGET_DIR="${TARGET:?}" cargo build --release -p blueprint --example hands_lab && CARGO_TARGET_DIR="$TARGET" cargo build --release -p abstraction --bins); rm -f "$X"
  [ -s k60/done ] || { "$TARGET/release/abstraction-build" build --buckets 60 --seed 1 --threads $T --out k60 > k60.txt 2>&1 && date -u > k60/done; }; log "card groups"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$PWD/k60\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > mwi.json
  "$TARGET/release/examples/hands_lab" train mwi.json 128 1317782 30760000 2400 1 mwi.bps > train.jsonl 2> train.err; log "trained $?: $(ls mwi*.bps)";;
fixed|forms)
  if [ $1 = fixed ]; then words=("$O&pays=0.06&credit=7.5" "$O&pays=0.15&$V"); else mapfile -t words < <(grep '^salt=' "$D/forms.txt"); [ ${#words[@]} = 4 ] || { log "forms.txt isn't there yet"; exit 1; }; fi
  F="${FILE:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"
  for first in ${BLOCKS:?}; do for a in folk::1317849:1318605 formula:TDR:1316671:1318601 amateur:GTD:1316671:1318602 learned:GR:1316671:1318603 gut::1316671:1318604; do
    IFS=: read -r kind letters players cards <<< "$a"; [[ " ${KINDS:-$kind} " = *" $kind "* ]] || continue; f=weak/$1-$kind-$(printf %03d $first).csv; [ -s "$f" ] && continue
    "${BIN:?}/examples/room" --file "$F" --arms "$(printf '%s\n' "${words[@]}" | sed "s/home=seat/&${letters:+\&kinds=$letters}/" | paste -sd,)" --table $kind --tables $players --seed $cards \
      --first $first --sessions ${SESSIONS:-40} --hands 300 --price 60 --threads $T --out "$f.part" > "$f.log" 2>&1 && mv "$f.part" "$f" && log "$f" || log "$f FAILED: $(tail -c 300 "$f.log")"
  done; done;;
esac
log "$1 ended"
