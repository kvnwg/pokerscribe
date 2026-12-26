#!/bin/bash
# README.md here: does fcpa6 win more from a file with finer cards? $0, 4 cores, about 3 hours (estimated). Nothing else heavy beside it. The same command goes on after a stop.
#   LAB=/home/user/lab setsid nohup bash docs/research/runs/next_tree/finer_attack/finer_attack.sh > ~/finer-attack.txt 2>&1 < /dev/null &
# The small tree, the rounds, the card tables and their sums are finer_five.sh's (../../shared_tree/). TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); S="$ROOT/docs/research/runs/shared_tree"; LAB=${LAB:-$HOME/next-tree-lab}; W=${W:-$LAB/finer-attack}; T=4
K="$W/tables"; F="$W/files"; O="$W/out"; mkdir -p "$K" "$F" "$O"; ROUNDS=20000000 EARLY=7000000 DEALS=200000; [ -z "${TINY:-}" ] || ROUNDS=300000 EARLY=100000 DEALS=400
SEARCH=${SEARCH:-$LAB/shared-bin/search}; CARDS=${CARDS:-$LAB/longer/target/release/abstraction-build}; AT=753b6d61a78119f1264544e28d94911ac3312317
R="read=never-all-in+near-all-in&map=1"; LEAN="blueprint:$LAB/files/lean-1.bps?tables=$LAB/tables/k60s&$R"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
if [ ! -x "$W/practise" ]; then
  log "build the trainer"; rm -rf "${W:?}/src"; mkdir -p "$W/src"
  { git -C "$ROOT" archive $AT engine data | tar x -C "$W/src" && (cd "$W/src" && patch -N -p1 < "$S/../council/two_files/second_lab/memory.patch" && patch -N -p1 < "$S/many_groups.patch") \
    && (cd "$W/src/engine" && CARGO_TARGET_DIR="$W/target" cargo build --release -p council --example practise) && cp "$W/target/release/examples/practise" "$W/practise"; } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
fi
cards() { # name, how it's built
  local name=$1; shift; [ -s "$K/$name/done" ] && return; log "card tables $name"; rm -rf "${K:?}/$name"
  "$CARDS" build "$@" --threads $T --out "$K/$name" > "$W/cards.txt" 2>&1 || stop "card tables $name" "$W/cards.txt"
  for s in river turn flop; do echo "sum $name $s $(sha256sum < "$K/$name/$s.abs" | cut -c1-16)"; done > "$K/$name/sums"
  diff <(grep "^sum $name " "$S/finer_five.txt") "$K/$name/sums" > "$W/sums.txt" || stop "card tables $name, the sums" "$W/sums.txt"
  date -u > "$K/$name/done"
}
build() {
  case $1 in
    k200) cards k200 --buckets 200;;
    flop) cards flop --flop 1000 --streets flop --over "$K/k200";;
    flopturn) cards flopturn --flop 1000 --turn 550 --streets turn,flop --over "$K/k200";;
    flopriver) cards flopriver --flop 1000 --turn 200 --river 300;;
    turn) [ -s "$K/turn/done" ] && return; build flopturn; log "card tables turn"; rm -rf "${K:?}/turn"; mkdir -p "$K/turn"       # nothing is built: flopturn's turn on k200's flop and river
      cp "$K/k200/river.abs" "$K/flopturn/turn.abs" "$K/k200/flop.abs" "$K/turn/" && for s in river turn flop; do echo "sum turn $s $(sha256sum < "$K/turn/$s.abs" | cut -c1-16)"; done > "$K/turn/sums"
      diff <(sed -n 's/^sum k200 \(river\|flop\) /sum turn \1 /p; s/^sum flopturn turn /sum turn turn /p' "$S/finer_five.txt" | sort) <(sort "$K/turn/sums") > "$W/sums.txt" || stop "card tables turn, the sums" "$W/sums.txt"
      date -u > "$K/turn/done";;
  esac
}
grep "^small " "$S/finer_five.txt" > "$W/small.txt"
attack() { # file's name (arm-set-when), arm
  [ -s "$O/fcpa6-$1.csv" ] && return
  "$SEARCH" lbr6 --against "blueprint:$F/$1.bps?tables=$K/$2&$R" --play "$LEAN" --settings fcpa6 --deals $DEALS --seed 1319717 --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.csv" > "$W/one" 2>&1 \
    && mv "$W/rows.csv" "$O/fcpa6-$1.csv" && rm -f "$F/$1.bps" && log "fcpa6 against $1 done" || stop "fcpa6 against $1" "$W/one"
}
one() { # arm, set: train, then the attacker on the same deals for every file. The file after a third of the rounds (`early`) is kept for later
  local n="$1-$2"; [ -s "$O/fcpa6-$n-late.csv" ] && return; build "$1"
  if [ ! -s "$O/train-$n.jsonl" ]; then
    log "train $n"; python3 -I "$S/spec.py" small "$K/$1" "$W/small.txt" $T > "$F/$1.json"
    "$W/practise" "$F/$1.json" $((1319714 + $2)) GR 0 $ROUNDS "early=$EARLY,late=$ROUNDS" 0 "$F/$n" > "$W/train.part" 2> "$W/train.err" && [ -s "$F/$n-late.bps" ] || stop "train $n" "$W/train.err"
    rm -f "$F/$n"-*.marks; mv "$W/train.part" "$O/train-$n.jsonl"
  fi
  attack "$n-late" "$1"
}
early() { attack "$1-$2-early" "$1"; }
# Look 1 of FINER_FIVE.md named `flopturn` at 15:47 UTC. Since 16:01 it asks whether `turn` (200 / 550 / 200) is better still, so that row comes right behind.
one k200 1; one flop 1; one flopturn 1; one turn 1
log "set 1 is through after all rounds"
early flopturn 1; early k200 1; early turn 1
log "set 1 is through"
# Set 2 only for the row that is named in the end: its name stands in $W/row.
r=$(cat "$W/row" 2>/dev/null || echo flopturn); one k200 2; one "$r" 2; early "$r" 2; early k200 2
log "finished"
