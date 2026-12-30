#!/bin/bash
# The runs of PLAN.md here. $0, offline, 4 cores, nothing heavy beside it. What is there already isn't done again: the same command goes on after a stop.
#   bash run.sh OUT build       the programs of this commit, into OUT/bin
#   bash run.sh OUT train       the lab file: five's tree, 60 card groups, one hour by the clock, into OUT/lab
#   bash run.sh OUT tables      step 1 (or FORMS=... CARDS=... FIRST=... ROWS=... for a later table): 25 rounds of 8 sessions a kind
# PRACTICE=1: one round on the practice cards, never counted.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); mkdir -p "${1:?}"; O=$(cd "$1" && pwd); shift; cd "$O" || exit 1
T=${THREADS:-4}; F=${FILE:-$O/lab/five-time.bps?tables=$O/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1}
FORMS=${FORMS:-$D/forms.txt}; FIRST=${FIRST:-70000}; CARDS=${CARDS:-1320422}; ROWS=${ROWS:-step1}; ROUNDS=${ROUNDS:-25}; N=${N:-8}; KINDS=${KINDS:-formula amateur learned gut folk}
[ -n "${PRACTICE:-}" ] && { ROWS=practice; ROUNDS=1; FIRST=90000; }
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
for step in "$@"; do case $step in
  build)
    mkdir -p bin lab; P="$ROOT/docs/research/runs/council/two_files/second_lab/memory.patch"; X="$ROOT/engine/crates/council/examples/practise.rs"
    (cd "$ROOT" && patch -s -p1 < "$P" && cd engine && cargo build --release -q -p abstraction --bins && cargo build --release -q -p council --example practise --example room --example lab; cp target/release/examples/{practise,room,lab} target/release/abstraction-build "$O/bin/")
    (cd "$ROOT" && patch -s -R -p1 < "$P"); log "built from $(git -C "$ROOT" rev-parse --short HEAD)" ;;
  train)
    [ -s lab/k60/river.abs ] || bin/abstraction-build build --buckets 60 --seed 1 --threads $T --out lab/k60 > lab/k60.log 2>&1; log "card groups"
    python3 -I "$ROOT/docs/research/runs/shared_tree/spec.py" five "$O/lab/k60" "$ROOT/docs/research/runs/shared_tree/trees.txt" $T > lab/five.json
    LEAST_GB=0.7 bin/practise lab/five.json 1320421 GR 0 31500000 0 3600 lab/five > lab/train.jsonl 2> lab/train.err; log "trained $?: $(tail -1 lab/train.jsonl | cut -c1-200)" ;;
  tables)
    mkdir -p "$ROWS"; arms=$(cut -d' ' -f2 "$FORMS" | paste -sd,); i=0
    for ((round = 0; round < ROUNDS; round++)); do i=0; for kind in formula amateur learned gut folk; do
      cards=$((CARDS + i)); i=$((i + 1)); [[ " $KINDS " = *" $kind "* ]] || continue; [ -n "${PRACTICE:-}" ] && cards=1320471
      out=$ROWS/$kind-$(printf %02d $round); [ -s "$out.csv" ] && continue
      bin/room --file "$F" --arms "$arms" --table $kind --tables $([ $kind = folk ] && echo 1317849 || echo 1316671) --seed $cards --first $((FIRST + round * N)) --sessions $N \
        --hands 300 --price 60 --threads $T --moves "$out.moves" --out "$out.part" > "$out.txt" 2>&1 < /dev/null && mv "$out.part" "$out.csv" && log "$ROWS $round $(head -1 "$out.txt")" || log "$out FAILED: $(tail -c 200 "$out.txt")"
    done; done; log "$ROWS: all rounds are through" ;;
  *) echo "no step $step"; exit 1 ;;
esac; done
