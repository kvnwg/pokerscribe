#!/bin/bash
# A book for two players (README.md), step by step. $0, a free machine with 4 cores and 15 GB. Every step goes on after a stop: what is there isn't made again.
#   bash two.sh build | room FILE... | try | speed MENU... | train NAME MENU ROUNDS SEED | judge STEP... | after
# L: the folder for everything that never goes into the repository. CARDS: the k200 tables. T: threads.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D" && git rev-parse --show-toplevel)
L=${L:-$HOME/two}; CARDS=${CARDS:-$HOME/abstraction/k200}; T=${T:-4}; export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$L/target}; BIN=$CARGO_TARGET_DIR/release; PY=${PY:-python3}
mkdir -p "$L/rows"; READ="read=never-all-in+near-all-in"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
menu() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$D/menus.txt"; }
spec() { # MENU ROUNDS SEED: five's recipe. Old rounds weigh less during the first 31.8%, in 40 steps, as in five's training
  printf '{"players":2,"stack_bb":%s,"menu":"spec:%s","abstraction":"%s","training":{"seed":%s,"threads":%s,"compact_scale":100.0,"regret_floor":-3100000.0,"linear":[%s,%s],"dense":{},"every_hand":true,"hands_per_deal":%s}}\n' \
    "${STACK:-100}" "$(menu "$1")" "$CARDS" "$3" "$T" $(($2 * 318 / 40000)) $(($2 * 318 / 40000 * 40)) "${HANDS:-128}"; }

build() {
  (cd "$ROOT/engine" && cargo build --release -p blueprint -p lbr6 --bins && cargo build --release -p blueprint --example heads_up_lbr) || { say "THE ENGINE DIDN'T BUILD"; exit 1; }
  (cd "$ROOT/engine" && cargo test --release -p blueprint --test two_players -- --nocapture) > "$L/test.txt" 2>&1 || { say "A TEST FAILED: $(tail -n 5 "$L/test.txt" | tr '\n' ' ')"; exit 1; }
  say "built and tested: $(grep 'test result' "$L/test.txt" | head -1)"
}

room() { # each FILE of an old job in its small form: the same numbers, a fraction of the room. The big one goes only after every number has been asked for again
  for f in "$@"; do
    [ -s "$f" ] || continue
    "$BIN/blueprint" small make "$f" "$f.small.part" > /dev/null && "$BIN/blueprint" small check "$f" "$f.small.part" > /dev/null && mv "$f.small.part" "${f%.bps}.small.bps" && rm "$f" \
      && say "room: $(basename "$f") in its small form, $(stat -c %s "${f%.bps}.small.bps") bytes" || { say "room: $f STAYS"; rm -f "$f.small.part"; }
  done
}

try() { # the whole way on a tiny scale, with practice seeds: does every program take a file of two players?
  local t=$L/try; mkdir -p "$t"
  spec five 200000 1321051 > "$t/a.json"; "$BIN/blueprint" train --spec "$t/a.json" --dir "$t/a" --until 200000 --snapshots 100000 --streamed-export on --report-minutes 1 > "$t/a.txt" 2>&1 || { say "TRY: the training failed"; exit 1; }
  L=$t FULL=$t/a/strategy-200000.bps HALF=$t/a/strategy-100000.bps SMALL=1 bash "$D/two.sh" judge half attack attack-wide old-attack thinking bots || { say "TRY FAILED"; exit 1; }
  say "try: every program takes a file of two players"
}

speed() { # rounds a second, after a minute of warming up
  for m in "$@"; do
    [ -s "$L/speed-$m.json" ] && continue
    spec "$m" 100000000 1321052 > "$L/speed-$m.spec.json"
    "$BIN/blueprint" bench --spec "$L/speed-$m.spec.json" --seconds "${SECONDS_EACH:-120}" --warmup 60 --threads "$T" > "$L/speed-$m.part" 2> "$L/speed-$m.err" && mv "$L/speed-$m.part" "$L/speed-$m.json" || say "speed $m FAILED: $(tail -c 200 "$L/speed-$m.err")"
  done; say "speed: $*"
}

life() { # a sign of life on the branch, every 20 minutes, as long as the training $1 with the name $2 lives
  [ -n "${BRANCH:-}" ] || return 0
  while sleep 1200; do
    kill -0 "$1" 2>/dev/null || return 0
    mkdir -p "$D/results"; tail -n 1 "$L/$2.txt" | cut -c 1-600 > "$D/results/life.txt"
    (cd "$ROOT" && git add "$D/results/life.txt" && git commit -qm "A BOOK FOR TWO PLAYERS: it trains, $(date -u +%H:%M) UTC" -- "$D/results/life.txt" && git push -q origin "HEAD:refs/heads/$BRANCH") 2>> "$L/push.txt" || say "a sign of life wasn't pushed; the next one takes it along"
  done
}

train() { # NAME MENU ROUNDS SEED: with a file at half of the practice. Saves every 20 minutes; the same line goes on after a stop. NAME: book, small-book, or partner with STACK=200
  local n=$1; mkdir -p "$L/$n"; [ -s "$L/$n.json" ] || spec "$2" "$3" "$4" > "$L/$n.json"
  "$BIN/blueprint" train --spec "$L/$n.json" --dir "$L/$n" --until "$3" --snapshots $(($3 / 2)) --every-minutes 20 --report-minutes 2 --streamed-export on >> "$L/$n.txt" 2>> "$L/$n.err" &
  local run=$!; echo $run > "$L/$n.pid"; life $run "$n" & wait $run && say "TRAINED: $n, $2, $3 rounds" || { say "THE TRAINING OF $n STOPPED: $(tail -c 300 "$L/$n.err")"; exit 1; }
}

judge() {
  local full=${FULL:?the book, strategy-ROUNDS.bps} half=${HALF:?the file at half} small=${SMALL:-} rows=$L/rows
  local few=1; [ -z "$small" ] || few=1000
  pair() { # NAME A B DEALS SEED: both in both chairs on the same cards
    [ -s "$rows/$1.json" ] || { "$BIN/blueprint" table-match --strategies "$2?$READ,$3?$READ" --lineup 0,1 --deals $(($4 / few)) --seed "$5" --threads "$T" --tables "$CARDS" --map on --out "$rows/$1.part" > /dev/null 2> "$rows/$1.err" && mv "$rows/$1.part" "$rows/$1.json" && say "judge $1: whole" || { say "judge $1 FAILED: $(tail -c 300 "$rows/$1.err")"; return 1; }; }; }
  against() { # NAME FILE SETTING DEALS SEED
    [ -s "$rows/$1.json" ] || { "$BIN/lbr6" --players 2 --against "blueprint:$2?$READ" --settings "$3" --deals $(($4 / few)) --seed "$5" --threads "$T" --tables "$CARDS" --out "$rows/$1.part" --deal-rows "$rows/$1.csv" > /dev/null 2> "$rows/$1.err" && mv "$rows/$1.part" "$rows/$1.json" && say "judge $1: whole" || { say "judge $1 FAILED: $(tail -c 300 "$rows/$1.err")"; return 1; }; }; }
  old() { # NAME FILE HANDS SEED STACK
    [ -s "$rows/$1.json" ] || { "$BIN/examples/heads_up_lbr" "$2" "${OLDSETTINGS:-fcpa14,b56_14}" $(($3 / few)) "$4" "$5" "$rows/deals" "$CARDS" > "$rows/$1.part" 2> "$rows/$1.err" && mv "$rows/$1.part" "$rows/$1.json" && say "judge $1: whole" || { say "judge $1 FAILED: $(tail -c 300 "$rows/$1.err")"; return 1; }; }; }
  for step in "$@"; do case $step in
    half) pair half "$full" "$half" 4000000 1321031 && pair half-again "$full" "$half" 4000000 1321032;;
    small-book) pair small-book "$full" "${SMALLBOOK:?}" 4000000 1321036 && pair small-book-again "$full" "$SMALLBOOK" 4000000 1321042;;
    attack) against fcpa6-full "$full" fcpa6 400000 1321037 && against fcpa6-half "$half" fcpa6 400000 1321037;;
    attack-wide) against wide-full "$full" wide-t 40000 1321038 && against wide-half "$half" wide-t 40000 1321038;;
    old-attack) old lbr-full "$full?$READ" 100000 778 100 && old lbr-half "$half?$READ" 100000 778 100;;
    old-book) # OLD: the heads-up file of Phase 6, or our own partner trained at 200 blinds. At 100 blinds each
      "$PY" "$D/match.py" --out "$rows/old-book" --a "blueprint:$full?tables=$CARDS&$READ&map=1" --b "blueprint:${OLD:?}?tables=$CARDS&map=1" --deals $((1000000 / few)) --seed 1321033 --threads "$T" \
        && "$PY" "$D/match.py" --out "$rows/old-book-again" --a "blueprint:$full?tables=$CARDS&$READ&map=1" --b "blueprint:$OLD?tables=$CARDS&map=1" --deals $((1000000 / few)) --seed 1321034 --threads "$T" && say "judge old-book: whole" || { say "judge old-book FAILED"; return 1; };;
    thinking) # the river thinking of FROZEN_RIVER.md, with six-lean's sizes, over the book against the book alone; both get the same luck. Why not D: README.md, section 4, "Question g"
      local think="over:streets=river&blind=0.2&known=0.01&menu=six-lean@" book="blueprint:$full?tables=$CARDS&$READ+tiny-first&map=1" name seed
      for name in river river-again; do [ $name = river ] && seed=1321040 || seed=1321039
        "$PY" "$D/match.py" --shared --out "$rows/$name" --a "$think$book" --b "$book" --deals "$([ -z "$small" ] && echo "${THINKDEALS:-180000}" || echo 8)" --seed $seed --threads "$T" --piece 10000 || { say "judge thinking FAILED"; return 1; }
      done; say "judge thinking: whole";;
    bots) # today's best file as it plays at two chairs (it calls everything), and the arena's own simple bots
      for bot in call tag tag-loose; do "$PY" "$D/match.py" --out "$rows/bot-$bot" --a "blueprint:$full?tables=$CARDS&$READ&map=1" --b "$bot" --deals $((400000 / few)) --seed 1321041 --threads "$T" || { say "judge bots FAILED"; return 1; }; done; say "judge bots: whole";;
    b0) "$PY" "$ROOT/tools/b0_arena.py" "blueprint:$full?tables=$CARDS&$READ&map=1" --deals "${B0DEALS:-60000}" --seed 1321043 --processes "$T" --out "$rows/b0.json" > "$rows/b0.txt" 2>&1 && say "judge b0: whole" || { say "judge b0 FAILED: $(tail -c 300 "$rows/b0.txt")"; return 1; };;
    *) echo "which step? $step"; return 1;;
  esac || return 1; done
}

after() { # when the book is trained: the partner at 200 blinds, then every question of section 4, one after the other, the rows pushed unread. A step that fails doesn't stop the others
  until grep -q "TRAINED: book," "$L/steps.txt"; do sleep 20; done
  export OLD=${OLD:-$L/partner/strategy-40000000.bps}
  [ -s "$OLD" ] || BRANCH= STACK=200 bash "$D/two.sh" train partner five 40000000 1321023
  for step in ${STEPS:-bots small-book half attack attack-wide old-attack old-book b0 thinking}; do
    if [ "$step" = thinking ]; then PIECE=${PIECE:-100} timeout "${THINKSECONDS:-14400}" bash "$D/two.sh" judge thinking; [ $? != 124 ] || say "judge thinking: its four hours are over"
    else bash "$D/two.sh" judge "$step"; fi
    mkdir -p "$D/results/rows"; cp "$L"/rows/*.json "$D/results/rows/"; [ ! -s "$L/rows/b0.txt" ] || cp "$L/rows/b0.txt" "$D/results/rows/"
    [ -z "${BRANCH:-}" ] || (cd "$ROOT" && git add "$D/results/rows" && git commit -qm "A BOOK FOR TWO PLAYERS: rows of the judging, unread: $step" -- "$D/results/rows" && git push -q origin "HEAD:refs/heads/$BRANCH") 2>> "$L/push.txt" || say "the rows of $step weren't pushed; the next step takes them along"
  done; say "AFTER: every step was tried"
}

what=${1:?build, room, try, speed, train, judge or after}; shift
case $what in build|room|try|speed|train|judge|after) "$what" "$@";; *) echo "no step $what"; exit 1;; esac
