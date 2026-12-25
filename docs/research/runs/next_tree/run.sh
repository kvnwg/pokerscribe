#!/bin/bash
# One free machine's pair for the next tree's test (PLAN.md here): today's tree, the bigger one and the one between, trained here, then all
# arms on the same cards. $0, 4 cores, 14 GB of memory, 45 GB of disk, about 4 hours.
#   echo 1 > /proc/sys/vm/overcommit_memory
#   M=2 bash docs/research/runs/next_tree/run.sh       from a checkout of claude/next-tree-1; M is 1 to 6
# Nothing else may run beside it: the trainings go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/next-tree-lines-$M.
# NOPUSH=1 and TINY=1 are for a trial, M=0.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); M=${M:?}; T=4; W=${W:-$HOME/next-tree-lab}
[[ $M =~ ^[0-6]$ ]] || { echo "M is 1 to 6 (0 is the trial)"; exit 1; }
[ "$M" != 0 ] || [ -n "${NOPUSH:-}" ] || { echo "M=0 is a trial: NOPUSH=1"; exit 1; }
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; BIN="$CARGO_TARGET_DIR/release"; F="$W/files"; O="$W/out"; K="$W/tables"; mkdir -p "$F" "$O" "$K"
S=$((1318351 + 12 * (M - 1))); [ "$M" != 0 ] || S=1318422
R="read=never-all-in+near-all-in"
if [ -n "${TINY:-}" ]; then LONG=40 SHORT=20 DEALS=4000 ODD=2000 SESSIONS=20 FCPA=200 WIDE=20 MORE=20; else LONG=2400 SHORT=900 DEALS=1000000 ODD=500000 SESSIONS=2000 FCPA=50000 WIDE=3000 MORE=8000; fi
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/$M" && cp "$W/steps.txt" "$D/lines/$M/" && tar cJf "$D/lines/$M/out.tar.xz" -C "$W" --exclude='*.part' out
  (cd "$ROOT" && git add "$D/lines/$M" && git commit -qm "The next tree, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }

if [ -z "${NOBUILD:-}" ] && [ ! -s "$W/built" ]; then
  log "build"; X="$ROOT/engine/crates/blueprint/examples/hands_lab.rs"; cp "$D/../trainer_hands/programs/hands_lab.rs" "$X"
  (cd "$ROOT/engine" && cargo build --release -p abstraction -p search -p outside --bins && cargo build --release -p folk --example arms && cargo build --release -p blueprint --example hands_lab) > "$W/build.txt" 2>&1
  code=$?; rm -f "$X"; [ $code = 0 ] || stop build "$W/build.txt"; date -u > "$W/built"
fi
# The outside bot's file, beside the card tables and the strangers: it needs 11 GB of memory, so no other training starts before it is there.
if [ ! -s "$W/b/B-small.plcp" ] && ! pgrep -f outside_bot/small/get.sh > /dev/null; then rm -f "$W/b.code"; log "B's download"; (BIN="$BIN" bash "$D/../outside_bot/small/get.sh" "$W/b" 1 > "$W/b.txt" 2>&1; echo $? > "$W/b.code") & fi
cards() { # folder, groups, seed
  [ -s "$K/$1/done" ] && return
  log "card tables $1"; rm -rf "${K:?}/$1"
  { "$BIN/abstraction-build" build --buckets "$2" --seed "$3" --threads $T --out "$K/$1" && "$BIN/abstraction-build" check "$K/$1"; } > "$W/$1.txt" 2>&1 || stop "card tables $1" "$W/$1.txt"
  cat "$K/$1"/*.abs | sha256sum | cut -d" " -f1 > "$O/$1.sha256"; date -u > "$K/$1/done"
}
cards k60 60 1; cards k60s 60 1317477; cards k42 42 1; save "card tables"
train() { # name, card tables, seed, rounds expected in 2400 s (they only set the discounts), seconds, files, threads
  [ -s "$O/train-$1.jsonl" ] && return
  log "train $1"; rm -f "$F/$1"-*; touch "$F/$1-1.go"
  python3 -I "$D/spec.py" "$1" "$1" "$K/$2" "$D/trees.txt" "${7:-$T}" > "$F/$1.json"
  "$BIN/examples/hands_lab" train "$F/$1.json" 128 "$3" "$(($4 * $5 / 2400))" "$5" "$6" "$F/$1.bps" > "$W/train-$1.part" 2> "$W/train-$1.err" && [ -s "$F/$1-$6.bps" ] || stop "train $1" "$W/train-$1.err"
  mv "$W/train-$1.part" "$O/train-$1.jsonl"; save "$1 trained"
}
# Three threads: B's download takes the fourth core. The trainer's threads wait for each other, so a crowded core stops all of them.
train lean k60s $S 33500000 $SHORT 1 3; train third k60s $((S + 1)) 36000000 $SHORT 1 3
while pgrep -f outside_bot/small/get.sh > /dev/null; do sleep 10; done; wait
[ -s "$W/b/B-small.plcp" ] || stop "B's download" "$W/b.txt"
log "B is there"
# Odd machines train today's tree first, even ones the bigger tree.
both="mwi wide"; [ $((M % 2)) = 0 ] && both="wide mwi"
for x in $both; do if [ $x = mwi ]; then train mwi k60 $((S + 2)) 30760000 $LONG 2; else train wide k42 $((S + 3)) 26000000 $LONG 2; fi; done

ours() { echo "blueprint:$F/$1.bps?tables=$K/$2&$R${3:-}&map=1"; }
B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"
FIRST="mwi=$(ours mwi-2 k60);wide=$(ours wide-2 k42);mwi-half=$(ours mwi-1 k60);wide-half=$(ours wide-1 k42);nearest=$(ours mwi-2 k60 +nearest)"
SECOND="two=nearer:$(ours mwi-1 k60)|$(ours between-1 k42);two-long=nearer:$(ours mwi-2 k60)|$(ours between-2 k42);between=$(ours between-2 k42)"
step() { # name, command: its output is kept only if it ends well
  local f="$O/$1"; shift; [ -s "$f" ] && return
  "$@" > "$W/one" 2> "$W/one.err" && mv "$W/one" "$f" && log "$(basename "$f") done" || log "$(basename "$f") FAILED: $(tail -c 300 "$W/one.err")"
}
play() { # the arms' group, the arms: all tables in one go, because opening the files takes a minute
  local w who at j="$W/jobs-$1"; : > "$j"
  for w in b third lean; do
    case $w in b) who=$B;; *) who=$(ours $w-1 k60s);; esac
    for at in five in; do echo "$O/$at-$w-$1.jsonl --at $at --who $who --deals $DEALS --seed $((S + 5)) --threads $T" >> "$j"; done
  done
  echo "$O/five-odd-$1.jsonl --at five --who odd:$(ours lean-1 k60s) --deals $ODD --seed $((S + 5)) --threads $T" >> "$j"
  # Players the sizes weren't chosen on: open people, from the 1,001st table on, and a fresh tuning seed of the exam's three kinds.
  echo "$O/folk-$1.jsonl --at folk --players 1317844 --first 1000 --sessions $SESSIONS --seed $((S + 6)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$1.jsonl --at $w --players 1316659 --sessions $SESSIONS --seed $((S + 6)) --threads $T" >> "$j"; done
  all "$1" "$2"
}
all() { # the group, the arms: every line of jobs-GROUP
  "$BIN/examples/arms" --arms "$2" --jobs "$W/jobs-$1" 2> "$W/arms-$1.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || log "arms $1 FAILED: $(tail -c 300 "$W/arms-$1.err")"
  save "played, $1"
}
more() { # the weak tables once more, other tables of the same players, for the floor at every kind (PLAN.md, rule 4)
  local w; echo "$O/folk-more.jsonl --at folk --players 1317844 --first 3000 --sessions $MORE --seed $((S + 6)) --threads $T" > "$W/jobs-more"
  for w in formula amateur learned; do echo "$O/$w-more.jsonl --at $w --players 1316659 --first 2000 --sessions $MORE --seed $((S + 6)) --threads $T" >> "$W/jobs-more"; done
  all more "mwi=$(arm mwi);wide=$(arm wide);two=$(arm two)"
}
attack() { # arm, its name
  step "fcpa6-$1.csv" attacked "$2" fcpa6 $FCPA $((S + 7)); step "wide-t-$1.csv" attacked "$2" wide-t $WIDE $((S + 8))
}
attacked() { "$BIN/search" lbr6 --against "$1" --play "$(ours lean-1 k60s)" --settings "$2" --deals "$3" --seed "$4" --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.csv" >&2 && cat "$W/rows.csv"; }
play first "$FIRST"
train between k42 $((S + 4)) 30000000 $LONG 2
play second "$SECOND"
arm() { echo "$FIRST;$SECOND" | tr ';' '\n' | sed -n "s/^$1=//p"; }
for a in mwi wide two two-long; do attack $a "$(arm $a)"; done; save attackers
[ -s "$O/learned-more.jsonl" ] || more
python3 -I "$D/read.py" one "$O" > "$W/one-pair.txt" 2>&1; log "machine $M finished"; save "the end"
