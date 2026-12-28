#!/bin/bash
# README.md: would even finer card groups win? A lab test on a small rented machine, by lab_machine/lab.py and plan.json. Six sets, one after the other, each worth reading alone.
#   build       the programs, from the engine beside this checkout
#   cards       the card tables of the three arms and of the strangers (sums.txt has their sums)
#   bot         the outside bot's small file, straight from its download (needs 11 GB of free memory)
#   strangers   trains `third` and `lean`, as long_practice.sh does
#   set N       trains the three arms, files after 50 and 100 million rounds, plays every table and fcpa6 (set 1 to 8). PRACTICE=1: small sizes and practice seeds only
#   page        which sets are whole, how long everything took: no figure. The reading is finer_still.py read, once, by the rule on README.md
# OUT: where everything goes. OUT/rows holds the results, OUT/work what a new machine makes again. T: threads.
# The same command goes on after a stop: a table that was played isn't played again, a training that was cut begins anew, and a set with all its rows trains nothing.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); S="$D/.."; T=${T:-$(nproc)}
W="$OUT/work"; K="$W/tables"; F="$W/files"; O="$OUT/rows"; BIN=${BIN:-$W/target/release}; mkdir -p "$K" "$F" "$O"; cd "$OUT"
ARMS="flopturn turn15 all15"; M=1000000 DEALS=1000000 SESSIONS=10000 FCPA=200000 ATTACKED=1320241; R="read=never-all-in+near-all-in&map=1"
[ -z "${PRACTICE:-}" ] || { M=${SMALL_M:-3000} DEALS=${SMALL_DEALS:-2000} SESSIONS=${SMALL_SESSIONS:-20} FCPA=${SMALL_FCPA:-200} ATTACKED=1320260; }
say() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
stop() { say "$1 FAILED: $(tail -c 300 "$2" 2> /dev/null)"; tail -5 "$2" >&2 || true; exit 1; }
ours() { echo "blueprint:$F/$1.bps?tables=$K/$2&$R"; }

build() {
  [ -z "${GIVEN_BIN:-}" ] || return 0       # a trial here with programs that are built
  (cd "$ROOT/engine" && CARGO_TARGET_DIR="$W/target" cargo build --release --locked -p council --example practise -p folk --example arms -p search --bin search \
    -p abstraction --bin abstraction-build -p outside --bin outside-small) > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  say "the programs are built, $(nproc) cores, $(free -g | awk 'NR==2{print $2}') GB"
}
tables() { # name, how it's built
  local n=$1; shift; [ -e "$K/$n/done" ] && return
  rm -rf "${K:?}/$n"; "$BIN/abstraction-build" build "$@" --threads "$T" --out "$K/$n" > "$W/cards-$n.txt" 2>&1 || stop "card tables $n" "$W/cards-$n.txt"
  [ -n "${OTHER_CARDS:-}" ] || python3 -I "$D/finer_still.py" sums "$K/$n" "$n" > "$W/sums.txt" 2>&1 || stop "card tables $n, the sums" "$W/sums.txt"
  date -u > "$K/$n/done"; say "card tables $n are made"
}
cards() {
  if [ -n "${OTHER_CARDS:-}" ]; then      # a trial: few groups, quickly made
    tables k200 --buckets 6; tables flopturn --flop 8 --turn 8 --streets turn,flop --over "$K/k200"; tables turn15 --flop 8 --turn 12 --streets turn,flop --over "$K/k200"; tables all15 --flop 12 --turn 12 --river 9; tables k60s --buckets 6 --seed 1317477; return
  fi
  tables k200 --buckets 200; tables flopturn --flop 1000 --turn 550 --streets turn,flop --over "$K/k200"; tables turn15 --flop 1000 --turn 1500 --streets turn,flop --over "$K/k200"
  tables all15 --flop 2000 --turn 1500 --river 500; tables k60s --buckets 60 --seed 1317477
}
bot() {
  [ -n "${PRACTICE:-}" ] && [ -z "${REAL_BOT:-}" ] && { say "a trial: no outside bot"; return; }
  [ -e "$W/b/done" ] && return; BIN="$BIN" bash "$S/../outside_bot/small/get.sh" "$W/b" "$T" > "$W/bot.txt" 2>&1 || stop "the outside bot" "$W/bot.txt"
  date -u > "$W/b/done"; say "the outside bot is here"
}
stranger() { # name, seed, millions of rounds, the discounts' rounds: long_practice.sh's
  [ -e "$F/$1-1.bps" ] && return; python3 -I "$S/spec.py" "$1" "$K/k60s" "$S/trees.txt" "$T" > "$F/$1.json"
  "$BIN/examples/practise" "$F/$1.json" "$2" GR 0 "$4" "1=$(($3 * M / 1000000))" 0 "$F/$1-new" > "$W/stranger.txt" 2>&1 || stop "train the stranger $1" "$W/stranger.txt"
  rm -f "$F/$1"-*.marks; mv "$F/$1-new-1.bps" "$F/$1-1.bps"; say "the stranger $1 is trained"
}
strangers() { [ -z "${PRACTICE:-}" ] || { stranger lean 1320257 10200000 12560000; stranger third 1320257 12000000 13500000; return; }; stranger lean 1320243 10200000 12560000; stranger third 1320244 12000000 13500000; }

set_() {
  local n=$1 seed cards arm f w at who j="$W/jobs" files="" todo=""; seed=$((1320221 + n - 1)) cards=$((1320231 + n - 1)); [ -z "${PRACTICE:-}" ] || seed=1320258 cards=1320259
  [[ $n =~ ^[1-8]$ ]] || { [ "$n" = 0 ] && [ -n "${PRACTICE:-}" ]; } || { echo "a set is 1 to 8, or 0 with PRACTICE=1" >&2; exit 1; }
  [ -e "$O/whole-$n.txt" ] && return
  local who_="third lean"; [ -e "$W/b/done" ] && who_="b third lean"
  # 1. The trainings, all three with the same seed. A set that broke off in its games on this machine finds its files here.
  for arm in $ARMS; do
    if ! [ -e "$F/$arm-$n-100.bps" ]; then
      rm -f "$F/$arm"-[0-9]-*; grep "^small " "$S/finer_five.txt" > "$W/small.txt"; python3 -I "$S/spec.py" small "$K/$arm" "$W/small.txt" "$T" > "$F/$arm.json"
      say "set $n: train $arm"
      "$BIN/examples/practise" "$F/$arm.json" "$seed" GR 0 $((100 * M)) "50=$((50 * M)),new=$((100 * M))" 0 "$F/$arm-$n" > "$W/train.txt" 2> "$W/train.err" || stop "set $n, train $arm" "$W/train.err"
      [ -s "$F/$arm-$n-50.bps" ] && [ -s "$F/$arm-$n-new.bps" ] || stop "set $n, train $arm, no file" "$W/train.err"
      rm -f "$F/$arm-$n"-*.marks; python3 -I "$D/finer_still.py" trained "$W/train.txt" > "$O/train-$arm-$n.jsonl.part"; mv "$O/train-$arm-$n.jsonl.part" "$O/train-$arm-$n.jsonl"; mv "$F/$arm-$n-new.bps" "$F/$arm-$n-100.bps"
    fi
  done
  # 2. The games, all six files on the same cards. A table's file is written whole or not at all.
  for f in 50 100; do for arm in $ARMS; do files="$files;$arm-$f=$(ours "$arm-$n-$f" "$arm")"; done; done; : > "$j"
  for w in $who_; do case $w in b) who="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200";; *) who=$(ours "$w-1" k60s);; esac
    for at in five in; do echo "$O/$at-$w-$n.jsonl --at $at --who $who --deals $DEALS --seed $cards --threads $T" >> "$j"; done; done
  echo "$O/folk-$n.jsonl --at folk --players 1317844 --first 70000 --sessions $SESSIONS --seed $cards --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$n.jsonl --at $w --players 1316659 --first 70000 --sessions $SESSIONS --seed $cards --threads $T" >> "$j"; done
  while read -r f todo; do [ -s "$f" ] || echo "$f $todo"; done < "$j" > "$j.todo"
  if [ -s "$j.todo" ]; then "$BIN/examples/arms" --arms "${files#;}" --jobs "$j.todo" > "$W/arms.txt" 2> "$W/arms.err" || stop "set $n, games" "$W/arms.err"; fi
  say "set $n: every table is played"
  # 3. The attacker fcpa6 against the three files of the rule, the same deals in both of its sets (1 and 2, as in LONG.md).
  for arm in $ARMS; do
    [ "$n" -le 2 ] || break
    [ -s "$O/fcpa6-$arm-100-$n.csv" ] && continue
    "$BIN/search" lbr6 --against "$(ours "$arm-$n-100" "$arm")" --play "$(ours lean-1 k60s)" --settings fcpa6 --deals "$FCPA" --seed "$ATTACKED" --players 6 --threads "$T" --out "$W/report.json" --deal-rows "$W/rows.part" > "$W/one" 2>&1 \
      || stop "set $n, fcpa6 against $arm" "$W/one"; mv "$W/rows.part" "$O/fcpa6-$arm-100-$n.csv.part"; mv "$O/fcpa6-$arm-100-$n.csv.part" "$O/fcpa6-$arm-100-$n.csv"
  done
  echo "strangers: $who_" > "$O/whole-$n.txt.part"; mv "$O/whole-$n.txt.part" "$O/whole-$n.txt"; rm -f "$F"/{flopturn,turn15,all15}-"$n"-*; say "set $n is WHOLE"
}
case ${1:?} in
  build | cards | bot | strangers) "$1" ;;
  set) set_ "$2" ;;
  page) python3 -I "$D/finer_still.py" count "$O" > page.part && mv page.part page.txt ;;
  *) echo "unknown: $1" >&2; exit 1 ;;
esac
