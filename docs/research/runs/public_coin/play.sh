#!/bin/bash
# THE PUBLIC COIN AND THE FIFTH RAISE (README.md here): what does somebody win from five of our whole bot who looks up how it reads odd raises before the flop? One of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=1/17 BRANCH=claude/my-own bash docs/research/runs/public_coin/play.sh      the test (SET=test, or nothing). It starts detached and comes back at once
#   bash docs/research/runs/public_coin/play.sh look                                             what it is doing
#   bash docs/research/runs/public_coin/play.sh stop                                             stops it: at most the block in play is lost
# In the queue (../queue/README.md): MACHINE={N}/17 COMMIT={COMMIT} kit docs/research/runs/public_coin/play.sh
# The same start line goes on after any stop. It runs from a tree of its own that holds COMMIT to the letter, and touches no other work of the machine: a push lays its rows on top of what BRANCH (at REMOTE, origin if it isn't named) holds, and nothing else.
# It builds `forks`, checks our file, its mend and its card groups against their sha256, plays its share of the blocks and ends, or when MINUTES (600) are over, counted anew after each start, or at UNTIL (2027-01-01T12:00Z). The rows go to BRANCH every 15 minutes, UNREAD.
# TABLES=mended: only the third table, five of our bot with a coin of its own and the mend for the fifth raise (`small-fifth`), on the same cards; say it with look and stop too. Without it, the two tables of the test.
# EVENINGS=...: how many a table (the test: 120). ROWS_OF=claude/another: takes the rows of the same share from the branch of a machine that is gone, and goes on from there. SET=try: a few evenings on practice cards, never counted; read.py says the noise and the hours from them.
# The lab's try: LAB=1 with FIVE, FIVE_CARDS, PATCH, BIN, and any of SIZE, HANDS, EVERY, FOLDER.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
fail() { echo "NOT STARTED: $*"; exit 1; }
case "${SET:=test}" in test) EVENINGS=${EVENINGS:-120};; try) EVENINGS=${EVENINGS:-8};; *) fail "SET=test or SET=try";; esac
J=docs/research/runs/public_coin TABLES_HERE=
for t in public private mended; do for x in $(tr , ' ' <<< "${TABLES:-public,private}"); do [ "$x" != $t ] || TABLES_HERE+="${TABLES_HERE:+ }$t"; done; done
case "$TABLES_HERE" in "public private") AT=;; mended) AT=-mended;; *) fail "TABLES=public,private (or nothing), or TABLES=mended";; esac
OWN=public-coin-$SET$AT; KEEP=refs/kit/$OWN
export SET EVENINGS TABLES=${TABLES_HERE// /,} W="${FOLDER:-${HOME:?}/$OWN}"; export OUT="${W:?}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$1/pid" ] && [ -r "/proc/$(cat "$1/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$1/pid")/cmdline" 2>/dev/null | grep -q "public_coin/play.sh run\|strong_map/.*/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "blocks at each table: $(for t in $TABLES_HERE; do echo -n "$t $(ls "$OUT" | grep -c "^$t-[0-9]*.jsonl$"), "; done)now $(date -u +%H:%M) UTC"; runs "$W" && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs "$W" || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs "$W" && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0      # a block that was in play is written over
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/12"
[[ "$EVENINGS" =~ ^[0-9]+$ ]] && [ $((EVENINGS % 4)) = 0 ] || fail "EVENINGS=... a multiple of 4"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T12:00Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH; PACK=$J/rows/$SET/machine-$M-of-$N$AT.tar.xz

branch() { # what a branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$1") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$1:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index                                       # not the tree's own
  for wait in 2 4 8 16 0; do
    branch "$BRANCH" 2>> "$W/push.txt" && git read-tree $KEEP && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p $KEEP -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
place() { # WHAT SHA256 PLACE...: the first place that holds the very file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # NAME SHA256 BUILD...: the folder with the card groups, built if it isn't there (k200: about 20 minutes). SHA256: the river table's, or `flop:` and the flop table's; `any`: whatever that build gives (a file isn't played with other groups than its own)
  local name=$1 sha=${2#flop:} what=river d; [ "$sha" = "$2" ] && [ $sha != any ] || what=flop; shift 2
  good() { [ -f "$1/$what.abs" ] && { [ $sha = any ] || [ "$(sha256sum "$1/$what.abs" | cut -d ' ' -f 1)" = "$sha" ]; }; }
  for d in "$HOME/abstraction" "$HOME/braver-exam/cards" "$HOME/thinker-exam/cards" "$HOME/told-alone/cards" "$HOME/real-cheat/cards" "$HOME/two-files/cards" "$HOME/two-files-2/cards" "$HOME"/panel-*/cards "$HOME"/big-pots-*/cards "$HOME"/public-coin-*/cards "$W/cards"; do good "$d/$name" && { echo "$d/$name"; return 0; }; done
  d=$W/cards/$name-$(date +%s); mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1 &&
    good "$d" && mv "$d" "$W/cards/$name" && echo "$W/cards/$name" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs "$W" || { echo "It runs already."; exit 0; }
  for old in "$HOME"/two-files*/ "$HOME"/panel-*/ "$HOME"/big-pots-*/ "$HOME"/public-coin-*/; do [ "${old%/}" = "$W" ] || ! runs "${old%/}" || fail "another kit of this kind still runs here, in $old: stop that one first, by its own play.sh stop"; done
  rm -f "${W:?}/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/public-coin-tree $COMMIT; and the start line from there"
  for from in ${ROWS_OF:-} "$BRANCH"; do      # what is there already, here or on a branch, isn't played again
    branch "$from" || fail "the branch $from can't be asked for"
    ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  done
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE, $SET: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="PUBLIC COIN, ${SET^^}, ${AT:+THE MENDED TABLE, }${LAB:+LAB, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${LAB:-}" ]; then
  unset SIZE HANDS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p exam --example forks) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
# Our best bot to the letter (exam/told/FROZEN_NEXT.md). What is given here stands behind the words of every `read=` in its name: nothing, or a private coin, `+coin-NUMBER`, the same number in all.
P="$PATCH?from=1.6"
file() { echo "$FIVE?tables=$FIVE_CARDS&read=never-all-in+near-all-in+tiny-first$1&map=1"; }
plain() { echo "patched:blueprint:$(file "$1")|$P"; }
next() { echo "both:hands=posterior@river:council:$(file "$1")&patch=$P&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01&unless=lost@$(plain "$1")"; }
echo "{\"set\":\"$SET\",\"evenings\":$EVENINGS,\"tables\":[\"${TABLES_HERE// /\",\"}\"],\"arms\":[\"chart\",\"chart+fifth\"],\"file\":\"$(sha256sum "$FIVE" | cut -d ' ' -f 1)\"}" > "$OUT/set.jsonl.part"; mv "$OUT/set.jsonl.part" "$OUT/set.jsonl"
# One block. He always looks things up with the public coin, for that is all he has. The ruler's plain file is the five's own, so nothing of theirs but their council and their thinking is worked out as a fork.
play() { # TABLE SEED FIRST COUNT HANDS
  local own; case $1 in public) own=;; private) own=+coin-$((770000 + $3));; mended) own=+coin-$((770000 + $3))+small-fifth;; esac      # the private number: another one for every block
  "$BIN/examples/forks" --plain "$(plain "$own")" --arms "free:trick:chart:$(plain ""),free:trick:chart+fifth:$(plain "")" --table "bot:$(next "$own")" --seed "$2" --first "$3" --count "$4" --hands "$5" \
    --from-new yes --ways own,all --pairs 400 --each no --threads 4 < /dev/null; }
declare -A SEED=([test]=1322961 [try]=1322971)      # the same cards at every table
# Before anything else forty hands of practice at each table: a file, a card group or a word that isn't right shows here, in the first minutes. They go along with the rows: the reader looks whether all machines have played them alike.
[ -e "$W/works" ] || { : > "$W/first.txt"; for t in $TABLES_HERE; do play $t 1322980 0 1 40 > "$W/first.part" 2> "$W/first-said.txt" && [ -s "$W/first.part" ] && cat "$W/first.part" >> "$W/first.txt" || break; done
  [ "$(wc -l < "$W/first.txt")" = "$(wc -w <<< "$TABLES_HERE")" ] && cp "$W/first.txt" "$OUT/first.jsonl" && touch "$W/works" && say "the first forty hands of practice played at: $TABLES_HERE"; } || stop "the first hands didn't play: $(tail -c 200 "$W/first-said.txt" | tr '\n' ' ')"
# The blocks, in one list for all machines: TABLE:SEED:FIRST:COUNT, each table EVENINGS evenings from number 1,000 on.
blocks() { local e t; for ((e = 0; e < EVENINGS; e += ${SIZE:-4})); do for t in $TABLES_HERE; do echo "$t:${SEED[$SET]}:$((1000 + e)):${SIZE:-4}"; done; done; }
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
wrong=; i=0 have=0 due=0 longest=0; say "it plays until $(date -u -d "@$end" +%FT%H:%MZ) at the latest"
while IFS=: read -r what seed first count; do
  mine=$(((i + i / N) % N + 1)); i=$((i + 1)); [ $mine = "$M" ] || continue        # of every N blocks each machine gets one, and each time the next, so that no table hangs on one machine
  f=$OUT/$what-$first; due=$((due + 1))
  [ ! -s "$f.jsonl" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $((at + longest)) -lt "$end" ] || continue
  for again in 1 2; do play "$what" "$seed" "$first" "$count" "${HANDS:-300}" > "$f.part" 2> "$f.txt" && [ "$(wc -l < "$f.part")" = "$count" ] && mv "$f.part" "$f.jsonl" && break; done
  if [ -s "$f.jsonl" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f") $(($(date +%s) - at)) s" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done < <(blocks)
all="ALL ITS ROWS ARE THERE, $have blocks"; [ $have = $due ] || all="NOT ALL, $have OF ITS $due BLOCKS ARE THERE. The start line goes on"
say "over: $all"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $all$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
