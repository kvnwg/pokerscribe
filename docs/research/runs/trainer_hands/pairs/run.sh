#!/bin/bash
# One free machine's pair for the bigger tree's test (README.md here): today's tree and six-mwi, 128 hands a deal, 60 card groups, trained here,
# then both at the same tables. $0, 4 cores, 14 GB of memory, 20 GB of disk, about 2 hours 30 minutes.
#   M=1 bash docs/research/runs/trainer_hands/pairs/run.sh      from a checkout of claude/trainer-average-1; M is 1 to 6
# Nothing else may run beside it: the trainings go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/pair-lines-$M. NOPUSH=1 and TINY=1 are for a trial, M=7.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); M=${M:?}; T=4; W=${W:-$HOME/pair-lab}; L="$W/lab"; O="$W/out"
[[ $M =~ ^[1-7]$ ]] || { echo "M is 1 to 6 (7 is the trial)"; exit 1; }
[ "$M" != 7 ] || [ -n "${NOPUSH:-}" ] || { echo "M=7 is a trial: NOPUSH=1"; exit 1; }
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; BIN="$CARGO_TARGET_DIR/release"; mkdir -p "$L" "$O"
S=$((1317461 + 20 * (M - 1))); E=$((1316684 + M)); [ "$M" != 7 ] || E=1316699      # this machine's seeds: README.md
R="read=never-all-in+near-all-in"
# seconds of training for the pair and for the stranger, sessions of 300 hands (ten tables and resized bets, bots that always raise), deals (strangers, the same with the half-time files, fcpa6)
if [ -n "${TINY:-}" ]; then LONG=40 SHORT=20 SESSIONS=40 BOTS=20 DEALS=20000 HALF=20000 FCPA=400; else LONG=2400 SHORT=900 SESSIONS=4000 BOTS=1500 DEALS=3000000 HALF=1500000 FCPA=100000; fi
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() { # what for
  python3 -I "$D/pairs.py" pack "$O" "$M" > "$W/pair.json" 2>> "$W/push.log" || log "pack FAILED"
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines" && cp "$W/steps.txt" "$D/lines/steps-$M.txt" && cp "$W/pair.json" "$D/lines/pair-$M.json"
  (cd "$ROOT" && git add "$D/lines" && git commit -qm "The bigger tree's pairs, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/pair-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }

if [ -z "${NOBUILD:-}" ] && [ ! -s "$W/built" ]; then
  log "build"; X="$ROOT/engine/crates/blueprint/examples/hands_lab.rs"; mkdir -p "$(dirname "$X")"; cp "$D/../programs/hands_lab.rs" "$X"
  (cd "$ROOT/engine" && cargo build --release -p blueprint --bins --example hands_lab && cargo build --release -p abstraction -p lbr6 --bins && cargo build --release -p exam --example free_check) > "$W/build.txt" 2>&1
  code=$?; rm -f "$X"; [ $code = 0 ] || stop build "$W/build.txt"; date -u > "$W/built"
fi
cards() { # folder, seed: built as the project's own are, with 60 groups
  [ -s "$L/$1/done" ] && return
  log "card tables $1"; rm -rf "${L:?}/$1"
  "$BIN/abstraction-build" build --buckets 60 --seed "$2" --threads $T --out "$L/$1" > "$W/$1.txt" 2>&1 || stop "card tables $1" "$W/$1.txt"
  "$BIN/abstraction-build" check "$L/$1" >> "$W/$1.txt" 2>&1 || stop "check of $1" "$W/$1.txt"
  cat "$L/$1"/*.abs | sha256sum | cut -d" " -f1 > "$O/$1.sha256"; date -u > "$L/$1/done"
}
cards k60 1; cards k60s 1317477; save "card tables"
train() { # name, tree, card tables, seed, rounds expected (they only set the discounts), seconds, files
  [ -s "$O/train-$1.jsonl" ] && return
  local menu='"menu":"six-lean"'; [ "$2" = mwi ] && menu='"menu":"six-mwi","limp":"merged"'
  log "train $1"; rm -f "$L/$1"-*
  echo "{\"players\":6,\"stack_bb\":100,$menu,\"abstraction\":\"$L/$3\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$L/$1.json"
  touch "$L/$1-1.go"
  "$BIN/examples/hands_lab" train "$L/$1.json" 128 "$4" "$(($5 * $6 / 2400))" "$6" "$7" "$L/$1.bps" > "$W/train-$1.part" 2> "$W/train-$1.err" && [ -s "$L/$1-$7.bps" ] || stop "train $1" "$W/train-$1.err"
  mv "$W/train-$1.part" "$O/train-$1.jsonl"; save "$1 trained"
}
# Rounds in 2400 s, from the speed tests on 24 December (18:20 UTC). Odd machines train the bigger tree first, even ones today's.
train stranger lean k60s $S 44700000 $SHORT 1
both="mwi lean"; [ $((M % 2)) = 0 ] && both="lean mwi"
for x in $both; do if [ $x = mwi ]; then train mwi mwi k60 $((S + 1)) 30760000 $LONG 2; else train lean lean k60 $((S + 2)) 44700000 $LONG 2; fi; done

step() { # name, command: its output is kept only if it ends well
  local f="$O/$1"; shift; [ -s "$f" ] && return
  "$@" > "$W/one" 2> "$W/one.err" && mv "$W/one" "$f" && log "$(basename "$f") done" || log "$(basename "$f") FAILED: $(tail -c 300 "$W/one.err")"
}
among() { # tree, file, deals: alone among five strangers, and a stranger alone among five of it
  local l; for l in 0,1,1,1,1,1 1,0,0,0,0,0; do
    step "among-$1-$2-${l%%,*}.json" "$BIN/blueprint" table-match --strategies "$L/$1-$2.bps?$R,$L/stranger-1.bps?$R" --lineup $l --deals "$3" --seed $((S + 3)) --threads $T --aivat off --map on; done
}
seat() { step "free-$1.json" "$BIN/examples/free_check" --files "lean=$L/lean-2.bps,mwi=$L/mwi-2.bps" --tables "$L/k60" --at "$2" --seed "$3" --sessions "$4" --threads $T; }
among lean 2 $DEALS; among mwi 2 $DEALS; save "strangers"
i=5; for t in mixed stations nits tags lags maniacs fish247; do seat $t $t $((S + i)) $SESSIONS; i=$((i + 1)); done
for t in formula amateur learned; do seat $t $t $E $SESSIONS; done; save "ten tables"
for x in mwi lean; do
  step "fcpa6-$x.txt" "$BIN/lbr6" --against "blueprint:$L/$x-2.bps?$R" --settings fcpa6 --play "blueprint:$L/stranger-1.bps?$R" --deals $FCPA --seed $((S + 4)) --players 6 --threads $T \
    --out "$W/fcpa6-$x.json" --deal-rows "$O/fcpa6-$x.csv" --line-rows "$O/fcpa6-$x.lines.csv"; done; save fcpa6
seat odd "odd:$L/lean-2.bps" $((S + 12)) $SESSIONS; seat minraise bots:minraise $((S + 13)) $BOTS; seat raise bots:raise $((S + 14)) $BOTS; save "bets off the menu"
among lean 1 $HALF; among mwi 1 $HALF
python3 -I "$D/pairs.py" pack "$O" "$M" > /dev/null && python3 -I "$D/pairs.py" complete "$O" && log "machine $M finished" || log "machine $M: something is missing, run it again"
save "the end"
