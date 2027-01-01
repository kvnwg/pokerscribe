#!/bin/bash
# People who leave and others who sit down (README.md): what our best bot is worth at a table that changes, and whoever greets the newcomers, on one of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=3/17 BRANCH=claude/my-own UNTIL=2027-01-01T11:30Z WHERE="bot=1,2,3 second=3,4,5 small=5,6,7 big-tree=7,8" bash docs/research/runs/council/latecomers/play.sh
#                                                                                        starts it detached and comes back at once. The same line goes on after any stop (with a new UNTIL)
#   bash docs/research/runs/council/latecomers/play.sh look      what it is doing
#   bash docs/research/runs/council/latecomers/play.sh stop      stops it: at most the evenings in play are lost
# It runs from a tree of its own that holds COMMIT to the letter (START.md) and touches no other work of the machine: a push lays the rows on top of what BRANCH holds, and nothing else. It builds the
# engine, checks every file against its sha256, plays its share of the evenings (share.py), four at a time, until they are over, or UNTIL, or MINUTES (600) without it, and pushes the rows UNREAD every
# 15 minutes. Every machine keeps its MACHINE=K/N and all have the same WHERE (which machines hold which stranger's file; without a word: all). AS=5 plays the share of machine 5, for one that dropped out.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS and PATCH (any file of ours and a mend of it, or none; it sits for the strangers too), REMOTE, ROUNDS="1 1" (evenings a mixed cell, a weak kind), HANDS, DEALS, EVERY.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/latecomers; OWN=latecomers; ROWS=$J/rows
export W="${W:-$HOME/$OWN}"; export OUT="$W/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "latecomers/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "evenings: mixed $(ls "$OUT" | grep -c "^mixed-.*jsonl$"), five weak ones $(ls "$OUT" | grep -c "^five-.*jsonl$"), of $(cat "$W/blocks" 2>/dev/null | wc -l); now $(date -u +%H:%M) UTC"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/17"
A=${AS:-$M}; [[ "$A" =~ ^[0-9]+$ ]] && [ "$A" -ge 1 ] && [ "$A" -le "$N" ] || fail "AS=5: a machine's number"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T11:30Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH AS=$A WHERE="${WHERE:-}"

KEEP=refs/kit/$OWN; PACK=$ROWS/machine-$M-of-$N$([ "$A" = "$M" ] || echo "-as-$A").tar.xz
branch() { # what the branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$BRANCH:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.txt' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index                                       # not the tree's own
  for wait in 2 4 8 16 0; do
    branch 2>> "$W/push.txt" && git read-tree $KEEP && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p $KEEP -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
place() { # WHAT SHA256 PLACE...: the first place that holds the exam's own file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # NAME SHA256 BUILD...: the folder with the card groups, by the river table's sha256, built if it isn't there (k200: about 20 minutes)
  local name=$1 sha=$2 d; shift 2
  for d in "$HOME"/abstraction/$name "$HOME"/*/cards/$name "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  rm -f "${W:?}/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/latecomers-tree $COMMIT; and the start line from there"
  branch || fail "the branch $BRANCH can't be asked for"
  ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE$([ "$A" = "$M" ] || echo " as $A"): started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; export END=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="LATECOMERS, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N$([ "$A" = "$M" ] || echo " AS $A")"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
python3 -I $J/share.py "$A/$N" "$WHERE" ${PRACTICE:+practice ${ROUNDS:-1 1}} > "$W/share" || stop "no share"
plain() { echo "blueprint:$1?tables=$2&read=never-all-in+near-all-in&map=1"; }      # how a stranger's file reads bets, as in every exam
needs() { grep -q ":$1:" "$W/share"; }
gone() { say "$1 IS MISSING: $(tr '\n' ' ' < "$W/missing.txt")"; push "$NAME: $1 IS MISSING, everything else is played"; grep -v ":$1:" "$W/share" > "$W/share.part"; mv "$W/share.part" "$W/share"; }
if [ -z "${PRACTICE:-}" ]; then
  unset HANDS DEALS; K200=2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 $K200 --buckets 200) || stop "the cards of five are missing"
  BIG_TREE="" SMALL="" SECOND="" BOT=""; exec 2> "$W/missing.txt"
  needs big-tree && { x=$(place "big-tree" 05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c ~/bots/big-tree/*.bps) && BIG_TREE=$(plain "$x" "$FIVE_CARDS") || gone big-tree; }
  needs small && { x=$(place "small" ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/*.bps ~/bots/small/*.bps) &&
    y=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) && SMALL=$(plain "$x" "$y") || gone small; }
  needs second && { x=$(place "second" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/*.bps) &&
    y=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) && SECOND=$(plain "$x" "$y") || gone second; }
  needs bot && { x=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/*/B/B-small.plcp) && BOT="plcp:$x?tables=$(dirname "$x")/buckets-200" || gone bot; }
  exec 2>&1
else BIG_TREE=$(plain "$FIVE" "$FIVE_CARDS"); SMALL=$BIG_TREE SECOND=$BIG_TREE BOT=$BIG_TREE; fi
(cd engine && cargo build -q --release -p exam --example forks) || stop "the engine didn't build"
export BIN=$PWD/engine/target/release/examples/forks HANDS=${HANDS:-300} DEALS=${DEALS:-100} BIG_TREE SMALL SECOND BOT
# Three whole bots, thinking and all, word for word as they are frozen (tools/council/tests/test_latecomers.py holds them to the pages): the best bot of 30 December, today's, and today's with one word more.
FILE="$FIVE?tables=$FIVE_CARDS&read=never-all-in+near-all-in+tiny-first&map=1" MEND="${PATCH:+$PATCH?from=1.6}"
COUNCIL="council:$FILE${MEND:+&patch=$MEND}&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"
THINKS="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
UNDER="${MEND:+patched:}blueprint:$FILE${MEND:+|$MEND}"
DOORS="rise=0&door=0.02&fits=10:0.2&shout=1" PLAN="ahead=12:2&trust=10:0.2" TOLD="shared=off" WORD="later=30"
export PLAIN="blueprint:$FILE" BEFORE="both:$COUNCIL&rise=0.02|$THINKS@$UNDER" NEXT="both:hands=posterior@river:$COUNCIL&$DOORS&$PLAN&$TOLD|$THINKS&unless=lost@$UNDER"
export CURE="both:hands=posterior@river:$COUNCIL&$DOORS&$PLAN&$TOLD&$WORD|$THINKS&unless=lost@$UNDER"
export THIRD="$COUNCIL&$DOORS&$TOLD" GREETS="$COUNCIL&$DOORS&$TOLD&$WORD"
one() { # an evening at all three questions, on the same cards and with the same people. come: today's bot less the one before, where people come and go. stay: the same where nobody does. cure: the one with the word less today's, where they do
  IFS=: read -r table kind many stranger people cards number <<< "$1"; local f=$OUT/$table-$number at took x who; took=$(cat "$W/longest" 2>/dev/null || echo 0); at=$(date +%s)
  [ ! -s "$f.jsonl" ] || exit 0; [ $((at + took)) -lt "$END" ] || exit 0
  case $stranger in big-tree) who=$BIG_TREE;; small) who=$SMALL;; second) who=$SECOND;; bot) who=$BOT;; *) who="";; esac
  case $kind in folk) x=folk:still;; *) x=$kind;; esac; [ "$many" = 5 ] || x="mixed:$many:$kind:$who"
  ask() { # QUESTION ARM THIRD more words
    local q=$1 arm=$2 third=$3; shift 3
    "$BIN" --plain "$PLAIN" --arms "more:$arm" --price-on "$third" --deals "$DEALS" --table "$x" --players "$people" --seed "$cards" --hands "$HANDS" --first "$number" --count 1 --threads 1 --ways own "$@" 2> "$f.txt" < /dev/null | sed "s/^{/{\"question\":\"$q\",/"
    return "${PIPESTATUS[0]}"; }
  for again in 1 2; do
    { ask come "$NEXT than $BEFORE" "$THIRD" --arrivals 0.01 && ask stay "$NEXT than $BEFORE" "$THIRD" && ask cure "$CURE than $NEXT" "$GREETS" --arrivals 0.01; } > "$f.part" && [ "$(wc -l < "$f.part")" = 3 ] && mv "$f.part" "$f.jsonl" && break
  done
  if [ -e "$f.jsonl" ]; then took=$(($(date +%s) - at)); [ $took -le "$(cat "$W/longest" 2>/dev/null || echo 0)" ] || echo $took > "$W/longest"; echo "$(date -u +%FT%TZ) $table-$number $took s" >> "$W/steps.txt"
  else echo "$table-$number: $(tail -c 150 "$f.txt" | tr '\n' ' ')" >> "$W/wrong"; echo "$(date -u +%FT%TZ) CRASHED TWICE: $table-$number" >> "$W/steps.txt"; fi; }
export -f one; : > "$W/wrong"; echo 0 > "$W/longest"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
say "it plays until $(date -u -d "@$END" +%FT%H:%MZ) at the latest"
cp "$W/share" "$W/blocks"; xargs -P 4 -I{} bash -c 'one {}' < "$W/blocks"
due=$(wc -l < "$W/blocks"); have=$(while IFS=: read -r t _ _ _ _ _ n; do [ ! -e "$OUT/$t-$n.jsonl" ] || echo 1; done < "$W/blocks" | wc -l)
all="ALL ITS ROWS ARE THERE, $have evenings"; [ "$have" = "$due" ] || all="ITS TIME IS OVER, $have OF ITS $due EVENINGS ARE THERE. The start line goes on"
say "over: $all"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $all$([ ! -s "$W/wrong" ] || echo ", $(wc -l < "$W/wrong") CRASHED: $(head -n 1 "$W/wrong" | cut -c 1-120)")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
