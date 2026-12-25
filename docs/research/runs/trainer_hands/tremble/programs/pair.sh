#!/bin/bash
# The trembling hand's reading, one or more of its four pairs from start to end. $0, 4 cores, 14 GB of memory, 25 GB of disk.
#   bash docs/research/runs/trainer_hands/tremble/programs/pair.sh 3 4      from a checkout of claude/trainer-average-1; pairs are 1 to 4 (9 is a trial, with TINY=1)
# A pair is two fresh trainings one after the other, without a trembling hand and with the form that the pilot chose, then both at the same tables on the same cards.
# Nothing else may run beside the trainings: they go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The form is in form.txt here: NAME CHANCE LEAST, e.g. `c02 0.02 0.1`. If it isn't there yet, the script does everything that doesn't need it and then looks for it on origin/claude/trainer-average-1.
# It works on a copy of the checkout, commits nothing and pushes nothing. The figures: $W/pair-N.json, copied to ../lines/ when a pair is complete; then with the council on top.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); W=${W:-$HOME/tremble-lab}; T=4; SRC="$W/src"; BIN="$W/target/release"; mkdir -p "$W"
R="read=never-all-in+near-all-in"; HERE=docs/research/runs/trainer_hands/tremble/programs
if [ -n "${TINY:-}" ]; then SEC=20 EXPECTED=280000 DUEL=4000 SESSIONS=100 DEALS=200 COUNCIL=4; else SEC=720 EXPECTED=9000000 DUEL=200000 SESSIONS=24000 DEALS=50000 COUNCIL=100; fi
for n in "$@"; do [[ $n =~ ^[1-4]$ ]] || [ "$n${TINY:+t}" = 9t ] || { echo "pairs are 1 to 4 (9 with TINY=1 is a trial)"; exit 1; }; done; [ $# -gt 0 ] || { echo "which pairs?"; exit 1; }
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }

if [ ! -s "$W/built" ]; then
  log "build"; rm -rf "$SRC"; mkdir -p "$SRC"; (cd "$ROOT" && git archive HEAD engine docs/research/runs/exam/outside data) | tar x -C "$SRC" || stop "copy" /dev/null
  X="$SRC/engine/crates/blueprint/examples"; A="$ROOT/docs/research/runs/audit_2026_12_23/programs/vec/vec_lab.rs"
  { (cd "$SRC" && patch -p1 < "$D/marks.patch") && cp "$D/tremble_lab.rs" "$X/" && cp "$A" "$X/vec_lab.rs" && (cd "$X" && patch vec_lab.rs < "$D/duel.patch") \
    && cd "$SRC/engine" && export CARGO_TARGET_DIR="$W/target" && cargo build --release -p blueprint --example tremble_lab --example vec_lab && cargo build --release -p abstraction -p lbr6 --bins \
    && cargo build --release -p exam --example free_check && cargo build --release -p council --example lab; } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  date -u > "$W/built"; log "built"
fi
cards() { # folder, seed
  [ -s "$W/$1/done" ] && return
  rm -rf "${W:?}/$1"; "$BIN/abstraction-build" build --buckets 20 --seed "$2" --threads $T --out "$W/$1" > "$W/$1.txt" 2>&1 || stop "card tables $1" "$W/$1.txt"
  cat "$W/$1"/{flop,turn,river}.abs | sha256sum | cut -c1-16 > "$W/$1/done"; log "card tables $1: $(cat "$W/$1/done")"
}
cards k20 1; cards k20s 1317628      # e0's and the trembling file's, and the stranger's
for k in k20 k20s; do echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$W/$k\",\"training\":{\"seed\":1,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$W/$k.json"; done
train() { # name, spec, seed, chance, least, rounds, seconds
  [ -s "$W/$1.txt" ] && return
  "$BIN/examples/tremble_lab" "$W/$2.json" "$3" "$4" "$5" $EXPECTED "$6" "$7" "$W/$1" > "$W/part" 2> "$W/part.err" && mv "$W/part" "$W/$1.txt" && log "$1 trained: $(head -c 400 "$W/$1.txt" | tr -d '\n')" || stop "training $1" "$W/part.err"
}
train S k20s 1318046 0 plain 0 $((SEC * 11 / 12)); rm -f "$W/S-time.marks"      # this machine's stranger: other card groups, no trembling hand
duel() { "$BIN/examples/vec_lab" duel --spec "$W/k20.json" --rows "$W/k20.rows" --second "$W/k20s" --second-rows "$W/k20s.rows" --pairs "$1:$W/S-time.bps@2" --deals "$2" --from "$3" --seed "$4" --each "$5"; }
[ -s "$W/k20s.rows" ] || { duel "$W/S-time.bps" 4 0 1318100 "$W/try" > "$W/rows.txt" 2>&1; [ -s "$W/k20s.rows" ] || stop "rows" "$W/rows.txt"; log "rows"; }

form() { # sets NAME CHANCE LEAST; waits for the pilot's choice
  local f="$D/form.txt"
  until [ -s "$W/form.txt" ]; do
    if [ -n "${FORM:-}" ]; then echo "$FORM" > "$W/form.txt"; elif [ -s "$f" ]; then cp "$f" "$W/form.txt"
    else (cd "$ROOT" && git fetch -q origin claude/trainer-average-1 && git show "FETCH_HEAD:$HERE/form.txt" > "$W/form.part" 2> /dev/null && mv "$W/form.part" "$W/form.txt") || { [ -n "${told:-}" ] || log "waiting for form.txt"; told=1; sleep 30; }; fi
  done
  read -r NAME CHANCE LEAST < "$W/form.txt"; [ "$NAME" != none ] || { log "the pilot chose none: no reading"; exit 0; }
}
for n in "$@"; do
  first=$((1318058 + 2 * n)); [ "$n" != 9 ] || first=1318102
  train "e0$n" k20 $first 0 plain 0 $SEC; form
  N=$(python3 -I -c "import json,sys;print(json.loads(open(sys.argv[1]).readline())['rounds'])" "$W/e0$n.txt")
  train "$NAME$n" k20 $((first + 1)) "$CHANCE" "$LEAST" "$N" $SEC
done

for n in "$@"; do
  O="$W/pair$n"; mkdir -p "$O"; SEED=$((1318068 + 2 * n)); WEAK=$((1316691 + n)); [ "$n" != 9 ] || { SEED=1318104 WEAK=1316699; }; E="e0$n-time" A="$NAME$n-time" B="$NAME$n-rounds"
  step() { # output, command: kept only if it ends well; how well each situation was trained goes to seen.txt
    local f="$O/$1"; shift; [ -s "$f" ] && return
    "$@" > "$O/one" 2> "$O/one.err" && { grep -h '"marks"' "$O/one.err" | sed "s/^{/{\"at\": \"$(basename "$f")\", /" >> "$O/seen.txt"; mv "$O/one" "$f"; log "pair $n $(basename "$f") done"; } || stop "pair $n $(basename "$f")" "$O/one.err"
  }
  for x in $E $A $B; do [ -s "$O/duel-$x.done" ] && continue
    P=(); for i in 0 1 2 3; do duel "$W/$x.bps" $((DUEL / 4)) $((i * DUEL / 4)) $SEED "$O/duel-$x" > "$O/d.$x.$i" 2>&1 & P+=($!); done
    for p in "${P[@]}"; do wait "$p" || stop "pair $n among strangers $x" "$O/d.$x.0"; done; date -u > "$O/duel-$x.done"; log "pair $n $x among strangers done"; done
  for t in formula amateur learned; do step "weak-$t.0.json" "$BIN/examples/free_check" --files "$E=$W/$E.bps,$A=$W/$A.bps,$B=$W/$B.bps" --tables "$W/k20" --at $t --seed $WEAK --sessions $SESSIONS --threads $T; done
  for s in fcpa6 off6; do for x in $E $A; do step "$s-$x.txt" "$BIN/lbr6" --against "blueprint:$W/$x.bps?$R&tables=$W/k20" --settings $s --play "blueprint:$W/S-time.bps?$R&tables=$W/k20s" --deals $DEALS --seed $((SEED + 1)) --players 6 --threads $T \
    --out "$O/$s-$x.json" --deal-rows "$O/$s-$x.csv"; done; done
  python3 -I "$D/read_tremble.py" pack "$O" $E $A $B > "$W/pair-$n.json" || stop "pack $n" "$W/pair-$n.json"
  mkdir -p "$D/../lines" && cp "$W/pair-$n.json" "$D/../lines/pair-$n.json"; log "pair $n complete: docs/research/runs/trainer_hands/tremble/lines/pair-$n.json"
done
WORDS=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["options"])' "$SRC/docs/research/runs/exam/outside/council-pays-first.json") || exit 1
for n in "$@"; do O="$W/pair$n"; WEAK=$((1316691 + n)); [ "$n" != 9 ] || WEAK=1316699
  for t in formula amateur learned; do for x in "e0$n-time" "$NAME$n-time"; do f="$O/council-$t-$x.csv"; [ -s "$f" ] && continue
    "$BIN/examples/lab" --file "$W/$x.bps?tables=$W/k20&$R&map=1" --arms "$WORDS" --table $t --tables $WEAK --seed $WEAK --sessions $COUNCIL --price 240 --threads $T --out "$O/one" > "$O/one.out" 2> "$O/one.err" && mv "$O/one" "$f" && log "pair $n council $t $x done" \
      || stop "pair $n council $t $x" "$O/one.err"; done; done
  python3 -I "$D/read_tremble.py" pack "$O" "e0$n-time" "$NAME$n-time" "$NAME$n-rounds" > "$W/pair-$n.json" && cp "$W/pair-$n.json" "$D/../lines/pair-$n.json"; log "pair $n with the council complete: lines/pair-$n.json"
done
log "everything done"
