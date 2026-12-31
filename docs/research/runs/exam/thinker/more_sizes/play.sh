#!/bin/bash
# Thinking with more bet sizes on the real files (../README.md, "The kit"): what our whole bot wins more with the words `more-turn=` and `more-river=` than without them. One of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=1/1 BRANCH=claude/my-own MINUTES=600 bash docs/research/runs/exam/thinker/more_sizes/play.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/exam/thinker/more_sizes/play.sh look                                                          what it is doing
#   bash docs/research/runs/exam/thinker/more_sizes/play.sh stop                                                          stops it: at most the block in play is lost
# It builds `forks` and `think_clock`, checks the files and the card groups against their sha256, plays its share until MINUTES (80) are over, counted anew after each start, or until UNTIL (2026-12-31T13:00Z), and pushes the rows UNREAD to BRANCH every 15 minutes.
# A machine without one of the strangers leaves out his tables and says so. The outside bot's tables alone: ONLY=outside MACHINE=K/N ROUNDS=<as many rounds as the others have>; it ends when they are played.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, and any of SMALL, SECOND with their _CARDS (any files; PATCH too, if there is one), BOT=blueprint:FILE?tables=DIR&read=... in the outside bot's place, BIN, REMOTE, SIZE, HANDS, ROUNDS, CLOCK.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/exam/thinker/more_sizes; ROWS=$J/rows
export W="${W:-$HOME/more-sizes}"; export OUT="$W/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "more_sizes/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "whole rounds at each table: $(for t in second small think bot; do echo -n "$t $(ls "$OUT" | grep -c "^$t-[0-9]*.jsonl$"), "; done)now $(date -u +%H:%M) UTC"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs && { echo "IT STILL RUNS"; exit 1; }; rm -f "$OUT"/*.part; say "stopped on purpose. The start line goes on"; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/8"
[ -z "${ONLY:-}" ] || [ "$ONLY" = outside ] || fail "ONLY=outside, or nothing"
[ -z "${ONLY:-}" ] || [ -n "${PRACTICE:-}" ] || [[ "${ROUNDS:-}" =~ ^[0-9]+$ ]] || fail "ROUNDS=... as many as the others have (README.md)"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2026-12-31T13:00Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
PACK=${ONLY:-machine}; export COMMIT MACHINE BRANCH

# Our commit and the machine's own branch in one history, without force. What plays is the commit to the letter: older work of the branch stays in the history and out of the tree.
join() {
  git merge-base --is-ancestor "$COMMIT" HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
  ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
  if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
  else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
}
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  mkdir -p $ROWS; f=$ROWS/$PACK-$M-of-$N.tar.xz
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" $f || { say "the rows couldn't be packed"; exit 1; }
  for wait in 2 4 8 16 0; do
    git add -f $f; git commit -qm "$1" --allow-empty -- $f 2>> "$W/push.txt"
    git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$(git rev-parse HEAD)" ] && [ "$(git hash-object $f)" = "$(git rev-parse -q --verify "HEAD:$f")" ] && exit 0
    (join) >> "$W/push.txt" 2>&1; sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
place() { # WHAT SHA256 PLACE...: the first place that holds the exam's own file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # NAME RIVER_SHA256 BUILD...: the folder with the card groups, built if it isn't there (k200: about 20 minutes)
  local name=$1 sha=$2 d; shift 2
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$HOME/told-alone/cards/$name" "$HOME/real-cheat/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/play.sh || fail "the programs here aren't those of $COMMIT"
  [ ! -e $ROWS/$PACK-$M-of-$N.tar.xz ] || tar -xJf $ROWS/$PACK-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-80} * 60))}; NAME="MORE SIZES, ${ONLY:+$ONLY, }${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  unset SIZE HANDS CLOCK BOT SMALL SECOND; [ -n "${ONLY:-}" ] || unset ROUNDS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  BOT=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/bots/outside/*.plcp) && BOT_CARDS=${BOT%/*}/buckets-200 && [ -d "$BOT_CARDS" ] || { BOT=; say "WITHOUT the outside bot: its tables are left out"; }
  [ -n "$BOT" ] || [ -z "${ONLY:-}" ] || stop "the outside bot is missing"
  SMALL= SECOND=
  if [ -z "${ONLY:-}" ]; then
    SMALL=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) &&
      SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || { SMALL=; say "WITHOUT small: its tables are left out"; }
    SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) &&
      SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || { SECOND=; say "WITHOUT second: its tables are left out"; }
  fi
  (cd engine && cargo build -q --release -p exam --example forks && cargo build -q --release -p search --example think_clock) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
O="read=never-all-in+near-all-in&map=1"; T="read=never-all-in+near-all-in+tiny-first&map=1"; P=${PATCH:+$PATCH?from=1.6}
# Our bot to the letter (exam/braver/FROZEN_BRAVER.md): its file with the mend, its council, and the one with the head.
FILE="blueprint:$FIVE?tables=$FIVE_CARDS&$T"; [ -z "$P" ] || FILE="patched:$FILE|$P"
COUNCIL="council:$FIVE?tables=$FIVE_CARDS&$T${P:+&patch=$P}&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
# The thinking, today's and with the three sizes: they differ in the two words alone.
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$FILE"
MORE="more-turn=b0.25+b0.33+b0.75&more-river=b0.25+b0.33+b0.75&"
# The second figure (README): the same strangers, but from the turn on they think by their own file, as our bot does. Not on the flop, where they have played as their file.
MIND="streets=turn+river&live-turn=48/400/s200&stop=0.004&iters=1000/1000&blind=0.2&known=0.01"
declare -A HIS=([bot]="${BOT:+plcp:$BOT?tables=${BOT_CARDS:-}}" [small]="${SMALL:+blueprint:$SMALL?tables=${SMALL_CARDS:-}&$O}" [second]="${SECOND:+blueprint:$SECOND?tables=${SECOND_CARDS:-}&$O}")
[[ "${BOT:-}" != blueprint:* ]] || HIS[bot]=$BOT      # of the try alone: any file of ours in its place

# The clock first: this machine's own hands, one move after the other, with nothing else running.
clock() {
  local s=1321631 n=${CLOCK:-30} f=$OUT/clock w; [ -z "${PRACTICE:-}" ] || s=1321655
  [ -z "${ONLY:-}" ] && [ ! -s "$f-more.jsonl" ] || return 0
  "$BIN/examples/think_clock" spots "over:$THINK" "$s" $((n * N)) "$W/spots.jsonl" 2>> "$W/clock.txt" || return 1
  for w in today more; do
    "$BIN/examples/think_clock" play "over:$([ $w = today ] || echo "$MORE")$THINK" "$W/spots.jsonl" "$W/clock.bin" $((n * (M - 1))) "$n" 1 > "$f-$w.part" 2>> "$W/clock.txt" && mv "$f-$w.part" "$f-$w.jsonl" || return 1
  done; }
# The blocks, in one list for all machines: WHAT:SEED:FIRST:COUNT, every table once a round. The clock, never a figure, says where the list ends.
blocks() {
  local r x=${SIZE:-4} s=1321632; [ -z "${PRACTICE:-}" ] || s=1321656
  for ((r = 0; r < ${ROUNDS:-90}; r++)); do
    if [ "${ONLY:-}" = outside ]; then echo "bot:$s:$((61000 + x * r)):$x"; continue; fi
    echo "bot:$s:$((1000 + x * r)):$x"; echo "second:$((s + 1)):$((1000 + x * r)):$x"; echo "think:$((s + 3)):$((1000 + x * r)):$x"; echo "small:$((s + 2)):$((1000 + x * r)):$x"
  done
}
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
wrong=; clock || { wrong="the clock"; say "THE CLOCK DIDN'T RUN: $(tail -c 150 "$W/clock.txt" | tr '\n' ' ')"; }
i=0 have=0 due=0 longest=0; say "it plays until $(date -u -d "@$end" +%FT%H:%MZ) at the latest"
while IFS=: read -r what seed first count; do
  mine=$(((i + i / 4) % N + 1)); i=$((i + 1)); [ $mine = "$M" ] || continue        # shifted by one each round, so that no table hangs on one machine
  f=$OUT/$what-$first
  case $what in
    think) table="minds:over:$THINK" mind=;;       # our own bot with its council shut, which among five of its kind it is
    *) table="strong:${HIS[$what]}" mind="over:$MIND@${HIS[$what]}"; [ -n "${HIS[$what]}" ] || continue;;
  esac
  due=$((due + 1))
  [ ! -s "$f.jsonl" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $((at + longest)) -lt "$end" ] || { [ -n "${ROUNDS:-}" ] && continue || break; }
  for again in 1 2; do
    "$BIN/examples/forks" --plain "$FILE" --arms "more:both:$COUNCIL|over:$MORE$THINK than both:$COUNCIL|over:$THINK" --seed "$seed" --table "$table" --first "$first" --count "$count" --hands "${HANDS:-150}" --pairs 250 --turns whole:25:4:0.0001 ${mind:+--thinks "$mind"} --ways all --each no --threads 4 > "$f.part" 2> "$f.txt" < /dev/null
    [ $? = 0 ] && [ -s "$f.part" ] && mv "$f.part" "$f.jsonl" && break
  done
  if [ -s "$f.jsonl" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f") $(($(date +%s) - at)) s" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; rm -f "$f.part"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done < <(blocks)
all="ALL ITS ROWS ARE THERE, $have blocks"; [ -z "${ROUNDS:-}" ] || [ $have = $due ] || all="ITS TIME IS OVER, BUT ONLY $have OF ITS $due BLOCKS ARE THERE: the start line again"
say "over: $all"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $all$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
