#!/bin/bash
# The weak seats' reading: one or more of its four pairs from start to end. $0, 4 cores, 15 GB of memory, 30 GB of disk.
#   bash docs/research/runs/trainer_hands/weak_seats/programs/pair.sh 3      from a checkout of claude/weak-seats-1; pairs are 1 to 4 (9 is a trial, with TINY=1)
# A pair is three fresh trainings one after the other: nobody weak, the form that the pilot chose, and that form without two of the four kinds. Then all of them sit at the same tables on the same cards.
# The trainings go by rounds, not by the clock, so a slow or busy machine only takes longer. The same command goes on after a stop (a training that was cut off starts again).
# The form is in form.txt here: NAME CHANCE ROUNDS, e.g. `a10 0.1 7500000`: ROUNDS is what it makes in the time in which 9,000,000 are made without weak seats.
# If it isn't there yet, the script does everything that doesn't need it and then looks for it on origin/claude/weak-seats-1.
# It works on a copy of the checkout, commits nothing and pushes nothing. The figures: ../lines/pair-N.json, as soon as a pair is complete; then with the council on top.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); W=${W:-$HOME/weak-seats-lab}; T=4; SRC="$W/src"; BIN="$W/target/release"; HERE=docs/research/runs/trainer_hands/weak_seats/programs; mkdir -p "$W"
R="read=never-all-in+near-all-in"
if [ -n "${TINY:-}" ]; then FULL=200000 STRANGER=200000 DUEL=4000 SESSIONS=100 FOLK=40 DEALS=200 COUNCIL=4; else FULL=9000000 STRANGER=8000000 DUEL=200000 SESSIONS=24000 FOLK=12000 DEALS=${DEALS:-100000} COUNCIL=100; fi
for n in "$@"; do [[ $n =~ ^[1-4]$ ]] || [ "$n${TINY:+t}" = 9t ] || { echo "pairs are 1 to 4 (9 with TINY=1 is a trial)"; exit 1; }; done; [ $# -gt 0 ] || { echo "which pairs?"; exit 1; }
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }

if [ ! -s "$W/built" ]; then
  log "build"; rm -rf "$SRC"; mkdir -p "$SRC"; (cd "$ROOT" && git archive HEAD engine docs/research/runs/exam/outside data) | tar x -C "$SRC" || stop "copy" /dev/null
  X="$SRC/engine/crates/blueprint/examples"
  { cp "$ROOT/docs/research/runs/audit_2026_12_23/programs/vec/vec_lab.rs" "$X/" && (cd "$X" && patch vec_lab.rs < "$D/../../tremble/programs/duel.patch") && cd "$SRC/engine" && export CARGO_TARGET_DIR="$W/target" \
    && cargo build --release -p blueprint --example vec_lab && cargo build --release -p abstraction -p lbr6 --bins && cargo build --release -p exam --example free_check -p council --example lab --example practise; } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  date -u > "$W/built"; log "built"
fi
cards() { # folder, seed
  [ -s "$W/$1/done" ] && return
  rm -rf "${W:?}/$1"; "$BIN/abstraction-build" build --buckets 20 --seed "$2" --threads $T --out "$W/$1" > "$W/$1.txt" 2>&1 || stop "card tables $1" "$W/$1.txt"
  cat "$W/$1"/{flop,turn,river}.abs | sha256sum | cut -c1-16 > "$W/$1/done"; log "card tables $1: $(cat "$W/$1/done")"
}
cards k20 1; cards k20s 1317628      # ours, and the stranger's
for k in k20 k20s; do echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$W/$k\",\"training\":{\"seed\":1,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$W/$k.json"; done
train() { # file, spec, seed, kinds, chance, NAME=ROUNDS,...
  [ -s "$1.txt" ] && return
  "$BIN/examples/practise" "$W/$2.json" "$3" "$4" "$5" $FULL "$6" 0 "$1" > "$W/part" 2> "$W/part.err" && mv "$W/part" "$1.txt" && log "${1#"$W/"} trained: $(tr '\n' ' ' < "$1.txt")" || stop "training $1" "$W/part.err"; rm -f "$1"-*.marks
}
train "$W/S" k20s 1318046 GTDR 0 price=$STRANGER; S="$W/S-price.bps"      # this machine's stranger: other card groups, nobody weak
duel() { "$BIN/examples/vec_lab" duel --spec "$W/k20.json" --rows "$W/k20.rows" --second "$W/k20s" --second-rows "$W/k20s.rows" --pairs "$1:$S@2" --deals "$2" --from "$3" --seed "$4" --each "$5"; }
[ -s "$W/k20s.rows" ] || { duel "$S" 4 0 1318340 "$W/try" > "$W/rows.txt" 2>&1; [ -s "$W/k20s.rows" ] || stop "rows" "$W/rows.txt"; log "rows"; }

form() { # sets NAME CHANCE PRICE; waits for the pilot's choice
  until [ -s "$W/form.txt" ]; do
    if [ -n "${FORM:-}" ]; then echo "$FORM" > "$W/form.txt"; elif [ -s "$D/form.txt" ]; then cp "$D/form.txt" "$W/form.txt"
    else (cd "$ROOT" && git fetch -q origin claude/weak-seats-1 && git show "FETCH_HEAD:$HERE/form.txt" > "$W/form.part" 2> /dev/null && mv "$W/form.part" "$W/form.txt") || { [ -n "${told:-}" ] || log "waiting for form.txt"; told=1; sleep 30; }; fi
  done
  read -r NAME CHANCE PRICE < "$W/form.txt"; [ "$NAME" != none ] || { log "the pilot chose none: no reading"; exit 0; }
}
FILES="e0-price form-price form-full left-price"
numbers() { # the pair's seeds: trainings and cards on numbers of their own, the weak kinds on sessions of their own
  O="$W/pair$1"; mkdir -p "$O"; if [ "$1" = 9 ]; then TRAIN=1318341 CARDS=1318344 WEAK=1316699 PEOPLE=1317850 FROM=0; else TRAIN=$((1318312 + 3 * $1)) CARDS=$((1318325 + 2 * $1)) WEAK=1316666 PEOPLE=1317845 FROM=$((100000 * ($1 - 1))); fi
  if [ $(($1 % 2)) = 1 ]; then KINDS=GR; else KINDS=TD; fi     # the third file: pairs 1 and 3 never met learned types or doubles, pairs 2 and 4 never met formula players or amateurs
}
for n in "$@"; do numbers $n
  train "$O/e0" k20 $TRAIN GTDR 0 price=$FULL; form; [ -z "${TINY:-}" ] || PRICE=$((FULL * 5 / 6))
  train "$O/form" k20 $((TRAIN + 1)) GTDR "$CHANCE" "price=$PRICE,full=$FULL"; train "$O/left" k20 $((TRAIN + 2)) $KINDS "$CHANCE" "price=$PRICE"
done
for n in "$@"; do numbers $n
  step() { # output, command: kept only if it ends well
    local f="$O/$1"; shift; [ -s "$f" ] && return; "$@" > "$O/one" 2> "$O/one.err" && mv "$O/one" "$f" && log "pair $n $(basename "$f") done" || stop "pair $n $(basename "$f")" "$O/one.err"; }
  for x in $FILES; do [ -s "$O/duel-$x.done" ] && continue
    P=(); for i in 0 1 2 3; do duel "$O/$x.bps" $((DUEL / 4)) $((i * DUEL / 4)) $CARDS "$O/duel-$x" > "$O/d.$x.$i" 2>&1 & P+=($!); done
    for p in "${P[@]}"; do wait "$p" || stop "pair $n among strangers $x" "$O/d.$x.0"; done; date -u > "$O/duel-$x.done"; log "pair $n $x among strangers done"; done
  A=""; for x in $FILES; do A="$A,$x=$O/$x.bps"; done
  for t in formula amateur learned folk; do s=$WEAK k=$SESSIONS; [ $t != folk ] || s=$PEOPLE k=$FOLK
    step "weak-$t.0.json" "$BIN/examples/free_check" --files "${A#,}" --tables "$W/k20" --at $t --seed $s --first $FROM --sessions $k --threads $T; done
  for s in fcpa6 off6; do for x in e0-price form-price; do step "$s-$x.txt" "$BIN/lbr6" --against "blueprint:$O/$x.bps?$R" --settings $s --play "blueprint:$S?$R" --deals $DEALS --seed $((CARDS + 1)) --players 6 --threads $T \
    --out "$O/$s-$x.json" --deal-rows "$O/$s-$x.csv"; done; done
  python3 -I "$D/read_weak.py" pack "$O" $KINDS > "$W/pair-$n.json" || stop "pack $n" "$W/pair-$n.json"
  mkdir -p "$D/../lines" && cp "$W/pair-$n.json" "$D/../lines/pair-$n.json"; log "pair $n complete: docs/research/runs/trainer_hands/weak_seats/lines/pair-$n.json"
done
WORDS=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["options"])' "$SRC/docs/research/runs/exam/outside/council-pays-first.json") || exit 1
for n in "$@"; do numbers $n; AT="formula amateur"; [ $KINDS = TD ] || AT="learned folk"      # with the council on top, at the tables whose makers the third file never met
  for t in $AT; do for x in e0-price left-price; do f="$O/council-$t.$x.csv"; [ -s "$f" ] && continue; s=$WEAK; [ $t != folk ] || s=$PEOPLE
    "$BIN/examples/lab" --file "$O/$x.bps?tables=$W/k20&$R&map=1" --arms "$WORDS" --table $t --tables $s --seed $s --first $FROM --sessions $((2 * COUNCIL)) --price 60 --threads $T --out "$O/one" > "$O/one.out" 2> "$O/one.err" && mv "$O/one" "$f" && log "pair $n council $t $x done" \
      || stop "pair $n council $t $x" "$O/one.err"; done; done
  python3 -I "$D/read_weak.py" pack "$O" $KINDS > "$W/pair-$n.json" && cp "$W/pair-$n.json" "$D/../lines/pair-$n.json"; log "pair $n with the council complete: lines/pair-$n.json"
done
log "everything done"
