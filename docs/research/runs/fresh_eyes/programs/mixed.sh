#!/bin/bash
# ../MIXED.md, step by step: mixed.sh WORK (a folder outside the repository). $0, 4 cores. Goes on where it stopped.
set -uo pipefail
W=${1:?}; ROOT=$(git rev-parse --show-toplevel); D=$ROOT/docs/research/runs/fresh_eyes/programs; B=$ROOT/engine/target/release; mkdir -p "$W"
log() { echo "$(date -u +%H:%M:%S) $*" >> "$W/log"; }
if [ ! -x "$W/mixed" ]; then
  cp "$D/mixed.rs" "$ROOT/engine/crates/folk/examples/mixed.rs"
  (cd "$ROOT/engine" && cargo build --release -p abstraction --bins && cargo build --release -p council --example practise && cargo build --release -p folk --example mixed) > "$W/build.txt" 2>&1 || { log "BUILD FAILED"; exit 1; }
  cp "$B/abstraction-build" "$B/examples/practise" "$B/examples/mixed" "$W/"; rm "$ROOT/engine/crates/folk/examples/mixed.rs"; log built
fi
train() { # name, seed of the card groups, seed of the training
  [ -s "$W/$1/done" ] || { "$W/abstraction-build" build --buckets 20 --seed "$2" --threads 4 --out "$W/$1" > "$W/$1.txt" 2>&1 && touch "$W/$1/done" && echo 1 > "$W/$1/done" || { log "CARDS FAILED"; exit 1; }; log "cards $1"; }
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$W/$1\",\"training\":{\"seed\":1,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$W/$1.json"
  [ -s "$W/$1-file-time.bps" ] || { "$W/practise" "$W/$1.json" "$3" GTDR 0 9000000 0 720 "$W/$1-file" > "$W/$1-train.txt" 2>&1 || { log "TRAINING FAILED"; exit 1; }; log "trained $1"; }
}
train ours 1 1320341; train stranger 1317628 1320342
R="read=never-all-in+near-all-in&map=1"; F="$W/ours-file-time.bps?tables=$W/ours&$R"; S="blueprint:$W/stranger-file-time.bps?tables=$W/stranger&$R"
C="council:$F&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat"
play() { # weak players, first table, tables
  local f="$W/weak-$1-$(printf %04d "$2").jsonl"; [ -s "$f" ] && return
  "$W/mixed" --agent "blueprint:$F,$C&pays=0.06&credit=7.5,$C&pays=0.20&credit=5&agree=off&bluffs=agree" --strong "$S" --weak "$1" --seed 1317859 --first "$2" --sessions "$3" --threads 4 > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && log "weak $1 from $2" || { log "FAILED weak $1 from $2: $(tail -c 300 "$f.err")"; exit 1; }
}
[ "${2:-}" = practice ] && { time "$W/mixed" --agent "blueprint:$F,$C&pays=0.06&credit=7.5" --strong "$S" --weak 2 --seed 1317845 --first 9000 --sessions 8 --threads 4 | wc -l; exit; }
for r in 0 1 2 3; do play 5 $((r * 100)) 100; play 2 $((r * 200)) 200; play 1 $((r * 200)) 200; done; log "all there"
