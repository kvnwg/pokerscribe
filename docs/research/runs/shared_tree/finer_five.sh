#!/bin/bash
# FINER_FIVE.md: which finer cards should the shared tree `five` get at full size, more on the flop, on the turn, on the river, or none? $0, 4 cores, about 3 hours (estimated).
# A much smaller betting tree (`small` below) is trained with the REAL numbers of card groups, about as long per situation as the full size would be. Two sets of four trainings, then the games.
#   M=4 setsid nohup bash docs/research/runs/shared_tree/finer_five.sh > ~/finer-five.txt 2>&1 < /dev/null &        as root on machine 2, 3 or 4, may be started at any time
# It waits until five_long.sh and habits_long.sh are through here. If the games of `six` (six_long.sh, only shown, no rule) run then, it stops them and starts them again at the very end.
# Trainings go by rounds, not by the clock, so nothing here can be spoiled by another program. The same command goes on after a stop.
# The rows go UNREAD to the branch claude/next-tree-lines-$M, folder shared_tree/lines/fine-$M. NOPUSH=1 keeps them here. M=1 is the writer's own machine; M=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); M=${M:?}; T=4
LAB=${LAB:-$HOME/next-tree-lab}; L="$LAB/longer"; W=${W:-$LAB/fine}; K="$W/tables"; F="$W/files"; O="$W/out"; mkdir -p "$K" "$F" "$O"
[[ $M =~ ^[1-4]$ ]] || { [ "$M" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "M is 1 to 4 (0 with TINY=1 is a trial)"; exit 1; }
[ "$M" -gt 1 ] || NOPUSH=1
STRANGERS=${STRANGERS:-$LAB/files}; BIN=${BIN:-$L/six/target/release}; SMALL="$D/finer_five.txt"; ARMS=${ARMS:-k200 flop flopturn flopriver}; SETS=${SETS:-1 2}
KNOWN=${KNOWN-$([ "$M" -gt 1 ] || echo "$SETS")}      # after which sets 36 and 60 groups are trained too
ROUNDS=20000000 EARLY=7000000 DEALS=2000000 SESSIONS=10000 CURVE=1000000
[ -z "${TINY:-}" ] || ROUNDS=300000 EARLY=100000 DEALS=6000 SESSIONS=40 CURVE=3000
export LEAST_GB=0.7; unset FILES_AT
R="read=never-all-in+near-all-in"; AT=753b6d61a78119f1264544e28d94911ac3312317; TWO="$D/../council/two_files/second_lab"
seed() { [ "$M" = 0 ] && echo 1319840 || echo $((1319821 + 2 * (M - 1) + $1 - 1)); }      # of a set's trainings; its games have the seed ten higher
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() {
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/fine-$M" && cp "$W/steps.txt" "$D/lines/fine-$M/" && tar cJf "$D/lines/fine-$M/out.tar.xz" -C "$W" --exclude='*.part' out
  for try in 1 2 3 4; do
    (cd "$ROOT" && git add "$D/lines/fine-$M" && { git diff --cached --quiet || git commit -qm "FINER CARDS, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$W/push.log" && return; sleep $((try * 5))
  done; log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
no() { echo "$2" > "$W/no.txt"; stop "$1" "$W/no.txt"; }

# 1. The machine's other work first.
if [ "$M" -gt 1 ]; then
  log "waits for five's games and the habits"
  until grep -q "machine $M finished" "$L/five/steps.txt" 2> /dev/null && { grep -q "the habits are through" "$L/five/habits/steps.txt" 2> /dev/null || ! pgrep -f 'habits_long\.sh' > /dev/null; }; do sleep 10; done
  six=$(pgrep -f '^([^ ]*/)?bash ([^ ]*/)?six_long\.sh'); [ -z "$six" ] || { log "six_long.sh's games are stopped here, they go on at the very end"; echo yes > "$W/six-waits"; kill $six; sleep 1; pkill -f "^$L/six/target/release/(examples/(practise|arms)|search) "; sleep 5; }
fi
TRAINER=${TRAINER:-$W/target/release/examples/practise}
if [ ! -x "$TRAINER" ]; then      # the lab's trainer takes 256 card groups at most: many_groups.patch lifts that, and trains the same file to the byte with 200
  log "build the trainer"; rm -rf "${W:?}/src"; mkdir -p "$W/src"
  { git -C "$ROOT" archive $AT engine data | tar x -C "$W/src" && (cd "$W/src" && patch -N -p1 < "$TWO/memory.patch" && patch -N -p1 < "$D/many_groups.patch") \
    && (cd "$W/src/engine" && CARGO_TARGET_DIR="$W/target" cargo build --release -p council --example practise); } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
fi
for f in "$STRANGERS/lean-1.bps" "$STRANGERS/third-1.bps" "$LAB/tables/k60s/flop.abs" "$LAB/b/B-small.plcp" "$LAB/b/buckets-200" "$BIN/examples/arms"; do [ -e "$f" ] || no "the files it needs" "missing: $f"; done
[ "$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' ')" -ge 7 ] || no "the disk" "7 GB needed"

# 2. The card tables, each checked against the sums of the writer's machine (finer_five.txt): the same tables everywhere.
CARDS=${CARDS:-}; for c in "$LAB/two/target/release" "$L/target/release" "$LAB/bin" "$W/target/release"; do [ -n "$CARDS" ] || { [ -x "$c/abstraction-build" ] && CARDS="$c/abstraction-build"; }; done
[ -n "$CARDS" ] || { log "build the card tables' program"; (cd "$ROOT/engine" && CARGO_TARGET_DIR="$W/target" cargo build --release -p abstraction --bin abstraction-build) > "$W/build.txt" 2>&1 || stop build "$W/build.txt"; CARDS="$W/target/release/abstraction-build"; }
cards() { # name, how it's built
  local name=$1 s; shift; [ -s "$K/$name/done" ] && return; log "card tables $name"; rm -rf "${K:?}/$name"
  "$CARDS" build "$@" --threads $T --out "$K/$name" > "$W/cards-$name.txt" 2>&1 || stop "card tables $name" "$W/cards-$name.txt"
  for s in river turn flop; do echo "sum $name $s $(sha256sum < "$K/$name/$s.abs" | cut -c1-16)"; done > "$K/$name/sums"
  if grep -q "^sum $name " "$SMALL"; then diff <(grep "^sum $name " "$SMALL") "$K/$name/sums" > "$W/sums.txt" || stop "card tables $name, the sums" "$W/sums.txt"; else log "$name has no sums to compare with"; fi
  date -u > "$K/$name/done"
}
build() {
  case $1 in
    k200) cards k200 --buckets 200;;
    flop) build k200; cards flop --flop 1000 --streets flop --over "$K/k200";;
    flopturn) build k200; cards flopturn --flop 1000 --turn 550 --streets turn,flop --over "$K/k200";;
    flopriver) cards flopriver --flop 1000 --turn 200 --river 300;;
    k60|k36) cards "$1" --buckets "${1#k}";;
    turn) [ -s "$K/turn/done" ] || { build flopturn; log "card tables turn"; rm -rf "${K:?}/turn"; mkdir -p "$K/turn"      # flopturn's turn, and the flop and river of k200
      cp -L "$K/k200/river.abs" "$K/k200/flop.abs" "$K/flopturn/turn.abs" "$K/turn/" && for x in river turn flop; do echo "sum turn $x $(sha256sum < "$K/turn/$x.abs" | cut -c1-16)"; done > "$K/turn/sums"
      diff <(grep "^sum turn " "$SMALL") "$K/turn/sums" > "$W/sums.txt" || stop "card tables turn, the sums" "$W/sums.txt"; date -u > "$K/turn/done"; };;
  esac
}
for a in $ARMS; do build "$a"; done
save "the card tables are ready"

# 3. The sets. In a set every file has the same training seed and the same number of rounds, and all of them play the same cards.
ours() { echo "blueprint:$1?tables=$2&$R&map=1"; }
B="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"; LEAN=$(ours "$STRANGERS/lean-1.bps" "$LAB/tables/k60s"); THIRD=$(ours "$STRANGERS/third-1.bps" "$LAB/tables/k60s")
grep "^small " "$SMALL" > "$W/small.txt"
games() { # set, group, which file, deals, sessions of the weak kinds, the arms
  local j="$W/jobs" n; n=$(seed "$1"); [ "$M" = 0 ] || n=$((n + 10)); local arms="" a who w at; for a in $6; do arms="$arms;$a=$(ours "$F/$a-$1-$3.bps" "$K/$a")"; done; : > "$j"
  for w in b third lean; do case $w in b) who=$B;; third) who=$THIRD;; lean) who=$LEAN;; esac
    for at in five in; do echo "$O/$at-$w-$2-$1.jsonl --at $at --who $who --deals $4 --seed $n --threads $T" >> "$j"; done; done
  if [ "$5" != 0 ]; then
    echo "$O/folk-$2-$1.jsonl --at folk --players 1317844 --first 70000 --sessions $5 --seed $n --threads $T" >> "$j"
    for w in formula amateur learned; do echo "$O/$w-$2-$1.jsonl --at $w --players 1316659 --first 70000 --sessions $5 --seed $n --threads $T" >> "$j"; done
  fi
  "$BIN/examples/arms" --arms "${arms#;}" --jobs "$j" 2> "$W/arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "games $2, set $1" "$W/arms.err"
}
train() { # arm, set
  [ -s "$O/train-$1-$2.jsonl" ] && return; log "train $1, set $2"
  python3 -I "$D/spec.py" small "$K/$1" "$W/small.txt" $T > "$F/$1.json"
  "$TRAINER" "$F/$1.json" "$(seed "$2")" GR 0 $ROUNDS "early=$EARLY,late=$ROUNDS" 0 "$F/$1-$2" > "$W/train.part" 2> "$W/train.err" && [ -s "$F/$1-$2-late.bps" ] || stop "train $1, set $2" "$W/train.err"
  rm -f "$F/$1-$2"-*.marks; mv "$W/train.part" "$O/train-$1-$2.jsonl"
}
# FINER_FIVE.md, "Turn alone": TURN=1 trains and plays only the new row of each set in SETS, then the files after 7 million rounds of k200, flopturn and turn.
if [ -n "${TURN:-}" ]; then
  build turn
  for s in $SETS; do
    [ -s "$O/learned-turn-$s.jsonl" ] || { train turn "$s"; games "$s" turn late $DEALS $SESSIONS turn; rm -f "$F/turn-$s-late.bps"; }
    save "turn alone, set $s played, unread"
  done
  for s in $SETS; do
    [ -s "$O/learned-early-$s.jsonl" ] || games "$s" early early $CURVE $SESSIONS "k200 flopturn"
    [ -s "$O/learned-turnearly-$s.jsonl" ] || games "$s" turnearly early $CURVE $SESSIONS turn
    save "turn alone, set $s: the early files too, unread"
  done
  log "turn alone is through"; [ ! -s "$W/six-waits" ] || exec env -u TURN M="$M" LAB="$LAB" bash "$D/six_long.sh"; exit 0
fi
for s in $SETS; do
  if [ ! -s "$O/learned-late-$s.jsonl" ]; then
    for a in $ARMS; do train "$a" "$s"; done
    games "$s" late late $DEALS $SESSIONS "$ARMS"; rm -f "$F"/*-"$s"-late.bps
  fi
  # After the sets in KNOWN: the step we know, 36 against 60 groups on every street. Does the small tree feel it as today's tree did (+1.09)?
  if [[ " $KNOWN " = *" $s "* ]] && [ ! -s "$O/learned-known-$s.jsonl" ]; then
    for a in k60 k36; do build "$a"; train "$a" "$s"; done
    games "$s" known late $DEALS $SESSIONS "k60 k36"; rm -f "$F"/k60-"$s"-late.bps "$F"/k36-"$s"-late.bps
  fi
  save "set $s of $SETS played, unread"
done
log "machine $M finished, finer cards"; save "played, unread, the end"
# 4. Shown only: the same files after a third of the training. Does more training help the finer cards?
# The weak tables too since 15:50 UTC (the manager). A table that is there isn't played again.
for s in $SETS; do [ -s "$O/learned-early-$s.jsonl" ] || games "$s" early early $CURVE $SESSIONS "$ARMS"; done
log "the early files are played too"; save "the early files too, unread"
[ ! -s "$W/six-waits" ] || exec env M="$M" LAB="$LAB" bash "$D/six_long.sh"
