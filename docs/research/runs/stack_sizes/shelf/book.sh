#!/bin/bash
# A free book for the shelf (../SHELF_PLAN.md) on one free machine: 4 cores, 15 GB of memory, 30 GB of disk. $0. The same line goes on after any stop: what is there isn't made again.
#   L=folder bash docs/research/runs/stack_sizes/shelf/book.sh six-25 [two-50]          in the background, with a wait open
#   L=folder TRY=1 bash .../book.sh six-25                                              the whole way with 400,000 rounds and a practice seed, about 3 minutes a book after the card groups
# CARDS: `five`'s 200 card groups, if they are there; else they are built (12 minutes) and their sums compared. It ends with NAME.bps, its small form and both sums in steps.txt.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
L=${L:?}; mkdir -p "$L"; CARDS=${CARDS:-$L/k200}; export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$PWD/engine/target}; BIN=$CARGO_TARGET_DIR/release
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
stop() { log "STOPPED: $*"; exit 1; }
[ $# -gt 0 ] || stop "which book?"
(cd engine && cargo build --release --locked -p abstraction --bin abstraction-build && cargo build --release --locked -p trainer --bin trainer) > "$L/build.txt" 2>&1 || stop "the engine didn't build: $(tail -c 300 "$L/build.txt")"
[ -s "$CARDS/flop.abs" ] || { log "card groups"; "$BIN/abstraction-build" build --buckets 200 --seed 1 --threads 4 --out "$CARDS.part" > "$L/cards.txt" 2>&1 && mv "$CARDS.part" "$CARDS" || stop "card groups: $(tail -c 300 "$L/cards.txt")"; }
for x in river:2f5dad0a9ddcbf23 turn:5fca9a892093d47f flop:668e7275c81d5442; do     # the sums of the tables that `five` was trained on (../../shared_tree/finer_five.txt)
  [ "$(sha256sum "$CARDS/${x%:*}.abs" | cut -c1-16)" = "${x#*:}" ] || stop "the ${x%:*}'s card groups aren't \`five\`'s"
done
for name in "$@"; do
  run=$name${TRY:+-try}; [ ! -s "$L/$run.bps" ] || continue
  python3 -m tools.full_size.stack_tree "$name" "$L/$run.json" --cards "$CARDS" ${TRY:+--try} > /dev/null || stop "$name: no settings"
  mkdir -p "$L/$run"; more=; [ ! -s "$L/$run/checkpoint.ckpt" ] || more=--resume
  log "train $run $more"
  "$BIN/trainer" --config "$L/$run.json" --checkpoint-dir "$L/$run" $more >> "$L/$run.jsonl" 2>> "$L/$run.err" || stop "$run: $(tail -c 300 "$L/$run.err")"
  want=$(python3 -c "from tools.full_size import stack_tree as T; print(T.FREE['$name']['places'])"); read -r places players stack <<< "$("$BIN/trainer" info "$L/$run/strategy.bps" | python3 -c "
import json, sys; d = json.load(sys.stdin); print(d['slots'], d['table']['players'], d['table']['stack_bb'])")"
  [ "$places" = "$want" ] || stop "$run: the file has $places numbers, not $want"
  for f in "$L/$run/$name"-*.bps; do
    s=$L/$run-$(basename "$f" | sed "s/^$name-//;s/\.bps$//").small.bps
    "$BIN/trainer" small make "$f" "$s" > /dev/null && "$BIN/trainer" small check "$f" "$s" > /dev/null || stop "$run: the small form of $(basename "$f") isn't the same"
  done
  mv "$L/$run/strategy.bps" "$L/$run.bps"; rm -r "${L:?}/$run"
  log "TRAINED $run: $players players, $stack blinds, $places numbers"; (cd "$L" && sha256sum "$run.bps" "$run"-*.small.bps | tee -a steps.txt)
done
log "book.sh ended"
