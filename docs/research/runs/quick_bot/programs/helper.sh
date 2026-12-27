#!/bin/bash
# One part of ../README.md on a machine of its own. $0, 4 cores, 15 GB of memory, 15 GB of disk. From the repository's root:
#   PART=again bash docs/research/runs/quick_bot/programs/helper.sh        (the same command goes on after a stop)
#   again no-loose no-stretch again-2    trains 90 minutes, then plays about 130 (again 220): attackers, weak tables, five of the sealed bot
#   long long-400                        ONLY by the rule in ../README.md, question 4. Trains 9 hours (state saved every 30 minutes; long-400 needs 25 GB of disk), then plays about 3. With big-tree's file there also among five of it
#   weak-formula weak-amateur weak-learned weak-folk    the sealed bot with less of rule 4: one table each, about 90 minutes. Goes on with packed rows if rows/PART is in the checkout
#   attack                               the attackers against the sealed bot: 95 minutes, and 95 more with less of rule 4
#   weak-big attack-big                  the same rows for big-tree        needs big-tree's file
#   attack-big-cut                       the attackers against big-tree with rare moves dropped under 20%, 5% and 3%, half the deals     needs big-tree's file
#   learned-big                          a TRAINED attacker (ABR6) against big-tree, and against it with rare moves dropped under 20%, 5% and 3%: 3.5 hours    needs big-tree's file
#   learned-again                        the same attacker against `again` with its own learned rivers: 2 hours, on the machine that has played PART=again, after it
#   strangers                            among five of the outside bot     needs big-tree's file and makes the outside bot's (28.3 GB fetched twice, 50 minutes)
# big-tree's file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=): the manager knows how. It never goes into a repository.
# It builds the engine and the card groups (10 minutes), plays its rows and packs them UNREAD into docs/research/runs/quick_bot/rows/PART/. Commit that folder. Nothing else runs beside it.
set -uo pipefail
PART=${PART:?which part}; HERE=$PWD/docs/research/runs/quick_bot; export L=${L:-$HOME/quick}; mkdir -p "$L"; export OUT=$L/rows/$PART; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
# Rows of this part that another machine has played and packed: they are not played again.
[ ! -s "$HERE/rows/$PART/rows.tar.xz" ] || ls "$OUT"/*.csv > /dev/null 2>&1 || { tar xJf "$HERE/rows/$PART/rows.tar.xz" -C "$OUT" && say "goes on with $(ls "$OUT"/*.csv | wc -l) packed pieces"; } || exit 1
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
case $PART in weak-big|attack-big|attack-big-cut|learned-big|strangers) NEEDS_BIG=1;; *) NEEDS_BIG=;; esac
if [ -n "$NEEDS_BIG" ]; then
  [ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
fi
echo 1 > /proc/sys/vm/overcommit_memory 2> /dev/null
# The same play as an ordinary build, faster: our own machines have these instructions.
export CARGO_TARGET_DIR=$L/target RUSTFLAGS="-C target-cpu=x86-64-v3"
(cd engine && cargo build --release -p quick && cargo build --release -p search --bin search && cargo build --release -p folk --example stranger) || exit 1
[ "$PART" != strangers ] || (cd engine && cargo build --release -p outside) || exit 1
export BIN=$CARGO_TARGET_DIR/release; Q=$BIN/quick
BOT=docs/research/runs/week_bot/bot/weekbot.bin.xz
# The sealed bot's file (22 MB) isn't on main: from the checkout if it is there, else from the branch it was sealed on.
[ -s "$L/sealed.bin" ] || { { [ -s $BOT ] && cat $BOT || { git fetch -q origin claude/week-bot-1 && git show 0acb8f3e4:$BOT; }; } | xz -dc > "$L/sealed.new" && mv "$L/sealed.new" "$L/sealed.bin"; } || exit 1
groups() { [ -s "$L/groups$1.bin" ] || { say "card groups $1"; "$Q" groups "$L/groups$1.new" --groups "$1" 2>&1 | tail -1 && mv "$L/groups$1.new" "$L/groups$1.bin"; }; }
groups 200 || exit 1
(cd "$L" && sha256sum -c - <<< "c9f611e514ed819862ef6ca208357668fb1b09dec7fef705359fc7194234aeaf  sealed.bin
7f6da186f6424c4d25b7d0e55f5224ad97d21414bf56c5f2aac4ca9e2f0de0a4  groups200.bin") || { echo "not the sealed bot"; exit 1; }
export SEALED="quick:$L/sealed.bin?groups=$L/groups200.bin"
big() {
  [ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE is another file"; return 1; }
  [ -s "$L/k200/flop.abs" ] || (cd engine && cargo build --release -p abstraction) && [ -s "$L/k200/flop.abs" ] || "$BIN/abstraction-build" build --out "$L/k200" --buckets 200 --threads 4 || return 1
  export BIG="blueprint:$BIG_FILE?tables=$L/k200&read=never-all-in+near-all-in&map=1"
}
[ -z "$NEEDS_BIG" ] || big || exit 1
# made NAME GROUPS SEED ROUNDS [options]: trains it unless it is there. NAME.bin is the bot, NAME-river.bin keeps the rivers of two, NAME-third.bin is the state after a third.
made() {
  local name=$1 g=$2 seed=$3 rounds=$4; shift 4
  [ -s "$L/$name.bin" ] && return
  groups "$g" || return 1
  if [ ! -s "$L/$name.sums" ]; then
    say "training $name"
    "$Q" train "$L/groups$g.bin" "$L/$name.sums" --rounds "$rounds" --seed "$seed" --keep 30 "$@" 2>> "$OUT/$name-training.txt" || return 1
  fi
  say "trained $name"
  kept_rows || return 1
  if [ -s "$L/$name.sums.s20" ]; then "$Q" export "$L/groups$g.bin" "$L/$name.sums.s20" "$L/$name-third.bin" $CUT --river off >> "$OUT/$name-training.txt" && rm "$L/$name.sums.s20" || return 1; fi
  "$Q" export "$L/groups$g.bin" "$L/$name.sums" "$L/$name-river.bin" $CUT --river on >> "$OUT/$name-training.txt" || return 1
  "$Q" export "$L/groups$g.bin" "$L/$name.sums" "$L/$name.new" $CUT --river off >> "$OUT/$name-training.txt" && mv "$L/$name.new" "$L/$name.bin" || return 1
  sha256sum "$L/$name"*.bin >> "$OUT/$name-training.txt"
}
# Which rows the bot's file keeps, as in the sealed one's: worked out while these trainings run (cut.txt, from the branch if this copy hasn't got it yet).
kept_rows() {
  local at=docs/research/runs/quick_bot/programs/cut.txt try
  for try in 1 2 3 4 5 6 7 8 9 10 11 12; do
    CUT=$(cat "$at" 2> /dev/null) && [ -n "$CUT" ] && break
    git fetch -q origin claude/quick-bot-1 && CUT=$(git show FETCH_HEAD:$at 2> /dev/null) && [ -n "$CUT" ] && break
    say "waiting for cut.txt"; sleep 300
  done
  [ -n "$CUT" ] && say "the file keeps rows by: $CUT"
}
source "$HERE/programs/rows.sh"; source "$HERE/programs/learned.sh"
bot() { echo "quick:$L/$1.bin?groups=$L/groups${2:-200}.bin"; }
WEAK="formula amateur learned folk"
# one trained bot's tests: NAME GROUPS
tests() {
  attack "$1" fcpa6 "$(bot "$1" "$2")" 0 50000 && attack "$1" wide-t "$(bot "$1" "$2")" 0 11000 || return 1
  for t in $WEAK; do table "$1" "$t" "$(bot "$1" "$2")" 0 3000 || return 1; done
  table "$1" five-sealed "$(bot "$1" "$2")" 0 3000
}
# among five of big-tree, if its file is there: the named bots, the sealed one and big-tree itself: NAME GROUPS NAME GROUPS ...
among_big() {
  [ -s "$BIG_FILE" ] || { say "big-tree's file isn't here: its table is left out"; return 0; }
  big || return 1
  for ((from = 0; from < 5000; from += 1000)); do
    for ((k = 1; k < $#; k += 2)); do table "${!k}" five-big "$(bot "${!k}" "${@:k+1:1}")" $from $((from + 1000)) || return 1; done
    table sealed five-big "$SEALED" $from $((from + 1000)) && table big-tree five-big "$BIG" $from $((from + 1000)) || return 1
  done
}
case $PART in
  again)      made again 200 1319561 795.7 --snaps 20 && for x in again-third again; do attack $x-0 fcpa6 "$(bot $x)&clean=0" 0 50000 && attack $x-0 wide-t "$(bot $x)&clean=0" 0 11000 || exit 1; done && tests again 200 && for t in $WEAK; do table again-no-river "$t" "$(bot again-river)&river=off" 0 3000 || exit 1; done;;
  no-loose)   made no-loose 200 1319562 795.7 --loose 0 && tests no-loose 200;;
  no-stretch) made no-stretch 200 1319563 795.7 --stretch off && tests no-stretch 200;;
  again-2)    made again-2 200 1319564 795.7 && tests again-2 200;;
  long)       made long 200 1319565 4774 --snaps 20 && tests long 200 && among_big long 200 long-third 200 && tests long-third 200;;
  long-400)   made long-400 400 1319566 4774 --snaps 20 --cells 260 && tests long-400 400 && among_big long-400 400;;
  weak-formula|weak-amateur|weak-learned|weak-folk)
    t=${PART#weak-}
    for from in 0 1000 2000 3000 4000; do for x in "sealed " "clean-0 &clean=0" "clean-10 &clean=0.1"; do table "${x%% *}" "$t" "$SEALED${x#* }" $from $((from + 1000)) || exit 1; done; done;;
  weak-big)   for t in $WEAK; do table big-tree "$t" "$BIG" 0 5000 && table big-tree-cut "$t" "cut:0.2:$BIG" 0 5000 || exit 1; done
              for t in $WEAK; do table big-tree-cut5 "$t" "cut:0.05:$BIG" 0 3000 && table big-tree-cut3 "$t" "cut:0.03:$BIG" 0 3000 || exit 1; done;;
  attack)     attack sealed fcpa6 "$SEALED" 0 100000 && attack sealed wide-t "$SEALED" 0 22000 &&
              for x in "clean-0 &clean=0" "clean-10 &clean=0.1"; do attack "${x%% *}" fcpa6 "$SEALED${x#* }" 0 50000 && attack "${x%% *}" wide-t "$SEALED${x#* }" 0 11000 || exit 1; done;;
  attack-big) attack big-tree fcpa6 "$BIG" 0 100000 && attack big-tree wide-t "$BIG" 0 22000 && PLAY=$BIG attack sealed-same fcpa6 "$SEALED" 0 100000;;
  attack-big-cut) for x in "big-tree-cut 0.2" "big-tree-cut5 0.05" "big-tree-cut3 0.03"; do attack "${x% *}" fcpa6 "cut:${x#* }:$BIG" 0 50000 && attack "${x% *}" wide-t "cut:${x#* }:$BIG" 0 11000 || exit 1; done;;
  learned-big)
    B0="blueprint:$BIG_FILE?read=never-all-in+near-all-in"; export TABLES=$L/k200
    learned big-tree "$B0" big-tree-cut "cut:0.2:$B0" big-tree-cut5 "cut:0.05:$B0" big-tree-cut3 "cut:0.03:$B0";;
  learned-again)
    [ -s "$L/again-river.bin" ] || { echo "play PART=again on this machine first"; exit 1; }
    learned again-river "$(bot again-river)&river=off" again-river-0 "$(bot again-river)&river=off&clean=0";;
  strangers)
    # The outside bot's small file: from B_AT if the machine has it (B-small.plcp and buckets-200), else fetched.
    B_AT=${B_AT:-$HOME/search-road/B}; [ -s "$B_AT/B-small.plcp" ] && [ -s "$B_AT/buckets-200/meta.txt" ] || B_AT=$L/B
    [ -s "$B_AT/B-small.plcp" ] || BIN=$BIN bash docs/research/runs/outside_bot/small/get.sh "$B_AT" 4 || exit 1
    [ "$(sha256sum "$B_AT/B-small.plcp" | cut -c1-8)" = 5f436fba ] || { echo "$B_AT/B-small.plcp is another file"; exit 1; }
    export B="plcp:$B_AT/B-small.plcp?tables=$B_AT/buckets-200"
    for ((from = 0; from < 12000; from += 1000)); do table sealed five-outside "$SEALED" $from $((from + 1000)) && table big-tree five-outside "$BIG" $from $((from + 1000)) || exit 1; done;;
  try)        # the script itself, on practice seeds, two minutes
    export SEED=1319615; made try 200 1319613 0.3 --snaps 20 && for x in try try-third; do table $x learned "$(bot $x)" 0 4 && attack $x fcpa6 "$(bot $x)" 0 8 && attack $x wide-t "$(bot $x)" 0 4 || exit 1; done &&
      table try-no-river folk "$(bot try-river)&river=off" 0 4 && table try-cut formula "cut:0.2:$(bot try)" 0 4 && table try five-sealed "$(bot try)" 0 4;;
  *) echo "no part is called $PART"; exit 1;;
esac || { say "PART $PART STOPPED"; exit 1; }
to=$HERE/rows/$PART; mkdir -p "$to"; say "PART $PART DONE, unread: commit $to"
tar cJf "$to/rows.tar.xz" -C "$OUT" .
