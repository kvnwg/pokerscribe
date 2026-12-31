#!/bin/bash
# The one-blind question on the real files (README.md here, "The plan"): what our bot wins more with the word `ask:on:` than without it. One of N free machines (4 cores, 15 GB of memory), $0, an hour and a half at most.
#   COMMIT=... MACHINE=3/4 BRANCH=claude/my-own bash docs/research/runs/council/alone/one_blind/play.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/one_blind/play.sh look                                              what it is doing
# It builds `forks` and `asks`, checks the files and the card groups against their sha256, plays its share until MINUTES (80) are over, and pushes the rows UNREAD to BRANCH every 15 minutes.
# A machine without one of the strangers leaves out his tables and says so. The outside bot decides, so somebody has to hold it. If only one machine does:
#   ONLY=outside COMMIT=... MACHINE=1/1 BRANCH=... bash .../play.sh        there: it plays the outside bot's tables and nothing else, and the others go on as 1/4 to 4/4
# The second step (README.md, "The second step"), the whole bot with its thinking: STEP=2 before either line, also before `look`. It has its own folder, rows (rows2/) and headlines. The outside bot's tables are
# played by the machines started with ONLY=outside and by nobody else (or ONLY=short: two machines, 60 minutes, the outside bot's and two thirds of the time our own); everything there but the outside bot needs our own file alone.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, and any of SMALL, SECOND, BIG with their _CARDS (any files; PATCH too, if there is one), BOT=blueprint:FILE?tables=DIR&read=... in the outside bot's place, BIN, REMOTE, SIZE, HANDS, ROUNDS, EVENINGS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone/one_blind; ROWS=$J/rows
export STEP=${STEP:-1}; [[ "$STEP" =~ ^[12]$ ]] || { echo "STEP=2, or nothing"; exit 1; }
[ $STEP = 1 ] || { ROWS=$J/rows2; W=${W:-$HOME/one-blind-2}; }
export W="${W:-$HOME/one-blind}" OUT="${W:-$HOME/one-blind}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "one_blind/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/6"
[ -z "${ONLY:-}" ] || [ "$ONLY" = outside ] || [ "$ONLY$STEP" = short2 ] || fail "ONLY=outside, or nothing (or ONLY=short with STEP=2)"
PACK=machine; [ "${ONLY:-}" != short ] || PACK=short
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH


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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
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
echo $$ > "$W/pid"; from=$(date +%s); NAME="ONE BLIND, $([ $STEP = 1 ] || echo "SECOND STEP, ${ONLY:+$ONLY, }")${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  unset SIZE HANDS ROUNDS EVENINGS BOT SMALL SECOND BIG
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  BOT=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/bots/outside/*.plcp) && BOT_CARDS=${BOT%/*}/buckets-200 && [ -d "$BOT_CARDS" ] || { BOT=; say "WITHOUT the outside bot: its tables are left out"; }
  [ -n "$BOT" ] || [ -z "${ONLY:-}" ] || stop "the outside bot is missing"
  if [ $STEP = 2 ]; then SMALL= SECOND= BIG=; else
  SMALL=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) &&
    SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || { SMALL=; say "WITHOUT small: its tables are left out"; }
  SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) &&
    SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || { SECOND=; say "WITHOUT second: its tables are left out"; }
  BIG=$(place "big-tree in its small form" 05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c ~/bots/big-tree/strategy.bps ~/bots/big-tree/*.bps) && BIG_CARDS=$FIVE_CARDS || { BIG=; say "WITHOUT big-tree: its tables are left out"; }
  fi
  (cd engine && cargo build -q --release -p exam --example forks --example asks) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
O="read=never-all-in+near-all-in&map=1"; T="read=never-all-in+near-all-in+tiny-first&map=1"; P=${PATCH:+$PATCH?from=1.6}
# Our bot to the letter (exam/braver/FROZEN_BRAVER.md): its file with the mend, its council, and the one with the head.
FILE="blueprint:$FIVE?tables=$FIVE_CARDS&$T"; [ -z "$P" ] || FILE="patched:$FILE|$P"
COUNCIL="council:$FIVE?tables=$FIVE_CARDS&$T${P:+&patch=$P}&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
HEAD="both:$COUNCIL|over:$([ $STEP = 1 ] || echo "tiny=check&")streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$FILE"
declare -A HIS=([bot]="${BOT:+plcp:$BOT?tables=${BOT_CARDS:-}}" [small]="${SMALL:+blueprint:$SMALL?tables=${SMALL_CARDS:-}&$O}" [second]="${SECOND:+blueprint:$SECOND?tables=${SECOND_CARDS:-}&$O}" [big]="${BIG:+blueprint:$BIG?tables=${BIG_CARDS:-}&$O}")

[[ "${BOT:-}" != blueprint:* ]] || HIS[bot]=$BOT      # of the try alone: any file of ours in its place
# The blocks, in one list for all machines: WHAT:SEED:FIRST:COUNT. A round has every table once, the outside bot's and the folk's twice: they decide, and they are the noisiest. The clock, never a figure, says where the list ends.
blocks() {
  local r k what x=${SIZE:-8} s=1321261; local h=$(((x + 1) / 2)); local -a who=(bot small second big); [ -z "${PRACTICE:-}" ] || s=1321281
  for ((r = 0; r < ${ROUNDS:-60}; r++)); do
    echo "bot:$s:$((1000 + 2 * x * r)):$x"; echo "folk:$((s + 1)):$((1000 + 2 * x * r)):$x"; echo "ours:$((s + 2)):$((1000 + x * r)):$x"
    echo "head,bot:$((s + 11)):$((1000 + x * r)):$x"; echo "folk:$((s + 1)):$((1000 + 2 * x * r + x)):$x"; echo "bot:$s:$((1000 + 2 * x * r + x)):$x"
    for what in formula:6 learned:7 amateur:8 small:3 second:4 big:5; do echo "${what%:*}:$((s + ${what#*:})):$((1000 + h * r)):$h"; done
    # Two weak ones among three strangers: the kinds and the strangers change from round to round.
    set -- formula learned amateur; echo "mixed,${@:$((r % 3 + 1)):1},${who[r % 4]}:$((s + 9)):$((1000 + h * r)):$h"
    # Whole evenings really played against one who folds on purpose: three times and then a raise by the pot; three times with bad hands alone, and then the least raise, or what he always does.
    set -- "3,pot" "3<0.3,least" "3<0.3,himself"
    for k in 1 2 3; do echo "bait,${!k}:$((s + 10)):$((1000 + ${EVENINGS:-500} * (3 * r + k - 1))):${EVENINGS:-500}"; done
    echo "head,ours:$((s + 12)):$((1000 + h * r)):$h"
  done
}
# The second step's, all with the head: the outside bot's, or our own in turn with one among them who folds three times on purpose with bad hands and then does what he always does, or the least raise.
second() {
  local r x=${SIZE:-8} s=1321274; [ "${ONLY:-}" != short ] || x=${SIZE:-4}; [ -z "${PRACTICE:-}" ] || s=1321294
  for ((r = 0; r < ${ROUNDS:-90}; r++)); do
    [ "${ONLY:-}" != outside ] || { echo "head,bot:$s:$((1000 + x * r)):$x"; continue; }
    [ "${ONLY:-}" != short ] || { echo "head,ours:$((s + 1)):$((61000 + 2 * x * r)):$x"; echo "head,bot:$s:$((61000 + x * r)):$x"; echo "head,ours:$((s + 1)):$((61000 + 2 * x * r + x)):$x"; continue; }
    echo "head,ours:$((s + 1)):$((1000 + x * r)):$x"; echo "head,bait,3<0.3,himself:$((s + 2)):$((1000 + x * r)):$x"; echo "head,bait,3<0.3,least:$((s + 2)):$((31000 + x * r)):$x"
  done
}
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
ROUND=17 LIST=blocks; USUAL=80; [ $STEP = 1 ] || { ROUND=1000 LIST=second; }; [ "${ONLY:-}" != short ] || USUAL=60      # three kinds in turn for four machines: they take turns by themselves
i=0 have=0 longest=0 wrong=; say "it plays"
while IFS=: read -r what seed first count; do
  [ "${ONLY:-}" != outside ] || [[ $what =~ (^|,)bot$ ]] || continue
  mine=$(((i + i / ROUND) % N + 1)); i=$((i + 1)); [ $mine = "$M" ] || continue        # shifted by one each round, so that no table hangs on one machine
  IFS=, read -r kind one two three <<< "$what"; pair=$COUNCIL more=(); f=$OUT/${what//[<,]/-}-$first
  [ $kind != head ] || { kind=$one one=$two two=$three; pair=$HEAD; }
  case $kind in
    bot) table="strong:${HIS[bot]}"; [ -n "${HIS[bot]}" ] || continue;;
    ours) table=strong:same;;
    small|second|big) table="strong:${HIS[$kind]}"; [ -n "${HIS[$kind]}" ] || continue;;
    folk) table=folk:still; more=(--players 1317849);;
    mixed) table="mixed:2:$one:${HIS[$two]}"; more=(--players 1316671); [ -n "${HIS[$two]}" ] || continue;;
    bait) table="bait:1:$one:$two:$FILE";;
    *) table=$kind; more=(--players 1316671);;
  esac
  [ ! -s "$f.jsonl" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $(((at - from + longest) / 60)) -lt "${MINUTES:-$USUAL}" ] || break
  for again in 1 2; do
    if [ "$kind$STEP" = bait1 ]; then "$BIN/examples/asks" --arms "ask:on:$FILE,$FILE" --table "$table" --seed "$seed" --first "$first" --sessions "$count" --hands "${HANDS:-300}" --threads 4 --rows "$f.rows.part" > "$f.part" 2> "$f.txt" < /dev/null
    else "$BIN/examples/forks" --plain "$FILE" --arms "apart:ask:on:$pair than $pair,ask:on:$FILE" --seed "$seed" --table "$table" "${more[@]}" --first "$first" --count "$count" --hands "${HANDS:-300}" --pairs 40 --ways all --each no --threads 4 > "$f.part" 2> "$f.txt" < /dev/null; fi
    [ $? = 0 ] && [ -s "$f.part" ] && { [ "$kind$STEP" != bait1 ] || mv "$f.rows.part" "$f.rows"; } && mv "$f.part" "$f.jsonl" && break
  done
  if [ -s "$f.jsonl" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f") $(($(date +%s) - at)) s" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; rm -f "$f.part"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done < <($LIST)
say "its time is over: $have blocks"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
