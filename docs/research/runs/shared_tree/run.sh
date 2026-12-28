#!/bin/bash
# One free machine's pair for the shared tree's test (PLAN.md here): today's tree, the same one shared, and two richer shared trees, trained here,
# then all of them on the same cards. $0, 4 cores, 15 GB of memory, 45 GB of disk, about 4 and a half hours.
#   echo 1 > /proc/sys/vm/overcommit_memory
#   M=2 bash docs/research/runs/shared_tree/run.sh       from a checkout of claude/shared-tree-1; M is 1 to 5
# Nothing else may run beside it: the trainings go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/shared-tree-lines-$M. NOPUSH=1 keeps them here; TINY=1 with M=0 is a trial, NOB=1 there lets lean sit for the bot.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); M=${M:?}; T=4; W=${W:-$HOME/shared-tree-lab}
[[ $M =~ ^[0-5]$ ]] || { echo "M is 1 to 5 (0 is the trial)"; exit 1; }
[ "$M" != 0 ] || [ -n "${NOPUSH:-}" ] || { echo "M=0 is a trial: NOPUSH=1"; exit 1; }
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; BIN=${BIN:-$CARGO_TARGET_DIR/release}
F="$W/files-$M"; O="$W/out-$M"; K="$W/tables"; mkdir -p "$F" "$O" "$K"
S=$((1319041 + 12 * (M - 1))); [ "$M" != 0 ] || S=1319111
R="read=never-all-in+near-all-in"
if [ -n "${TINY:-}" ]; then LONG=60 SHORT=20 DEALS=4000 ODD=2000 SESSIONS=20 FCPA=200 WIDE=20; else LONG=2400 SHORT=900 DEALS=1000000 ODD=500000 SESSIONS=10000 FCPA=50000 WIDE=3000; fi
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps-$M.txt"; }
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/$M" && cp "$W/steps-$M.txt" "$D/lines/$M/steps.txt" && tar cJf "$D/lines/$M/out.tar.xz" -C "$W" "out-$M"
  (cd "$ROOT" && git add "$D/lines/$M" && git commit -qm "The shared tree, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/shared-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }

if [ -z "${NOBUILD:-}" ] && [ ! -s "$W/built" ]; then
  log "build"; X="$ROOT/engine/crates/blueprint/examples/hands_lab.rs"; cp "$D/../trainer_hands/programs/hands_lab.rs" "$X"
  (cd "$ROOT/engine" && cargo build --release -p abstraction -p search -p outside --bins && cargo build --release -p folk --example arms && cargo build --release -p blueprint --example hands_lab) > "$W/build.txt" 2>&1
  code=$?; rm -f "$X"; [ $code = 0 ] || stop build "$W/build.txt"; date -u > "$W/built"
fi
# The outside bot's file, beside the card tables and the strangers: it needs 11 GB of memory, so no other training starts before it is there.
if [ -z "${NOB:-}" ] && [ ! -s "$W/b/B-small.plcp" ] && ! pgrep -f outside_bot/small/get.sh > /dev/null; then rm -f "$W/b.code"; log "B's download"; (BIN="$BIN" bash "$D/../outside_bot/small/get.sh" "$W/b" 1 > "$W/b.txt" 2>&1; echo $? > "$W/b.code") & fi
cards() { # folder, groups, seed
  if [ ! -s "$K/$1/done" ]; then
    log "card tables $1"; rm -rf "${K:?}/$1"
    { "$BIN/abstraction-build" build --buckets "$2" --seed "$3" --threads $T --out "$K/$1" && "$BIN/abstraction-build" check "$K/$1"; } > "$W/$1.txt" 2>&1 || stop "card tables $1" "$W/$1.txt"
    date -u > "$K/$1/done"
  fi
  [ -s "$O/$1.sha256" ] || cat "$K/$1"/*.abs | sha256sum | cut -d" " -f1 > "$O/$1.sha256"
}
cards k60 60 1; cards k60s 60 1317477; save "card tables"
train() { # name, card tables, seed, rounds expected in 2400 s (they only set the discounts), seconds, files, threads
  [ -s "$O/train-$1.jsonl" ] && return
  # The last file must be on the disk first: while gigabytes of it wait to be written, a new training gets its memory three times slower.
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train $1"; rm -f "${F:?}/${1:?}"-[0-9]*; touch "$F/$1-1.go"
  python3 -I "$D/spec.py" "$1" "$K/$2" "$D/trees.txt" "${7:-$T}" > "$F/$1.json"
  "$BIN/examples/hands_lab" train "$F/$1.json" 128 "$3" "$(($4 * $5 / 2400))" "$5" "$6" "$F/$1.bps" > "$W/train-$1.part" 2> "$W/train-$1.err" && [ -s "$F/$1-$6.bps" ] || stop "train $1" "$W/train-$1.err"
  mv "$W/train-$1.part" "$O/train-$1.jsonl"; save "$1 trained"
}
# Three threads: B's download takes the fourth core. The trainer's threads wait for each other, so a crowded core stops all of them.
train lean k60s $S 33500000 $SHORT 1 3; train third k60s $((S + 1)) 36000000 $SHORT 1 3
if [ -z "${NOB:-}" ]; then
  while pgrep -f outside_bot/small/get.sh > /dev/null; do sleep 10; done; wait
  [ -s "$W/b/B-small.plcp" ] || stop "B's download" "$W/b.txt"
  log "B is there"
fi
# Every machine begins with another tree, so none of them always gets the quiet hours.
ours4=(mwi mwi-s rich rich2)
for i in 0 1 2 3; do
  case ${ours4[$(((i + M) % 4))]} in
    mwi) train mwi k60 $((S + 2)) 24000000 $LONG 2;;
    mwi-s) train mwi-s k60 $((S + 3)) 25500000 $LONG 2;;
    rich) train rich k60 $((S + 4)) 23500000 $LONG 2;;
    rich2) train rich2 k60 $((S + 5)) 22000000 $LONG 2;;
  esac
done

ours() { echo "blueprint:$F/$1.bps?tables=$K/$2&$R&map=1"; }
B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"; [ -z "${NOB:-}" ] || B=$(ours lean-1 k60s)
FIRST="mwi=$(ours mwi-2 k60);mwi-s=$(ours mwi-s-2 k60);rich=$(ours rich-2 k60);rich2=$(ours rich2-2 k60)"
SECOND="mwi-half=$(ours mwi-1 k60);mwi-s-half=$(ours mwi-s-1 k60);rich-half=$(ours rich-1 k60);rich2-half=$(ours rich2-1 k60)"
step() { # name, command: its output is kept only if it ends well
  local f="$O/$1"; shift; [ -s "$f" ] && return
  "$@" > "$W/one" 2> "$W/one.err" && mv "$W/one" "$f" && log "$(basename "$f") done" || log "$(basename "$f") FAILED: $(tail -c 300 "$W/one.err")"
}
play() { # the arms' group, the arms, sessions a weak kind: all tables in one go, because opening the files takes a minute
  local w who at j="$W/jobs-$1"; [ -s "$O/learned-$1.jsonl" ] && return; : > "$j"
  for w in b third lean; do
    case $w in b) who=$B;; *) who=$(ours $w-1 k60s);; esac
    for at in five in; do echo "$O/$at-$w-$1.jsonl --at $at --who $who --deals $DEALS --seed $((S + 6)) --threads $T" >> "$j"; done
  done
  echo "$O/five-odd-$1.jsonl --at five --who odd:$(ours lean-1 k60s) --deals $ODD --seed $((S + 6)) --threads $T" >> "$j"
  # Open people only, from the 1,001st table on, and the tuning seed of the exam's three kinds that the next tree's test used too.
  echo "$O/folk-$1.jsonl --at folk --players 1317844 --first 1000 --sessions $3 --seed $((S + 7)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$1.jsonl --at $w --players 1316659 --sessions $3 --seed $((S + 7)) --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "$2" --jobs "$j" 2> "$W/arms-$1.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || log "arms $1 FAILED: $(tail -c 300 "$W/arms-$1.err")"
  save "played, $1"
}
arm() { echo "$FIRST" | tr ';' '\n' | sed -n "s/^$1=//p"; }
attacked() { "$BIN/search" lbr6 --against "$1" --play "$(ours lean-1 k60s)" --settings "$2" --deals "$3" --seed "$4" --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.csv" >&2 && cat "$W/rows.csv"; }
play first "$FIRST" $SESSIONS
for a in mwi mwi-s rich rich2; do step "fcpa6-$a.csv" attacked "$(arm $a)" fcpa6 $FCPA $((S + 8)); step "wide-t-$a.csv" attacked "$(arm $a)" wide-t $WIDE $((S + 9)); done; save attackers
play second "$SECOND" $((SESSIONS / 5))
python3 -I "$D/read.py" one "$O" > "$W/one-pair-$M.txt" 2>&1; log "machine $M finished"; save "the end"
