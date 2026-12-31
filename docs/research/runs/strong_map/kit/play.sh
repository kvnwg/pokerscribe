#!/bin/bash
# Moves that two files agree on, on the real files (README.md here): what our whole bot wins more with the word `adviser=` than without it, once with four-flopturn as the second file and once
# with SECOND_ADVISER (a file by ../near.sh; ~/bots/near/near.bps with ~/abstraction/k60n if it isn't named, and left out if there is none). One of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=1/1 BRANCH=claude/my-own MINUTES=600 bash docs/research/runs/strong_map/kit/play.sh      starts it detached and comes back at once. The same line goes on after any stop
#   ... MACHINE=1/1 FROM=200 ...                                                                              the one machine that holds `near`: rounds 200 and on, which no other machine reaches, every table in turn
#   bash docs/research/runs/strong_map/kit/play.sh look                                                          what it is doing
#   bash docs/research/runs/strong_map/kit/play.sh stop                                                          stops it: at most the block in play is lost
# It runs from a tree of its own that holds COMMIT to the letter (README.md, "For the free machines"), and touches no other work of the machine: a push lays the rows on top of what BRANCH holds, and nothing else.
# It builds `forks` and `think_clock`, checks the files and the card groups against their sha256, plays its share of ROUNDS (400) and ends, or when MINUTES (600) are over, counted anew after each start, or at UNTIL (2027-01-01T06:00Z), and pushes the rows UNREAD to BRANCH every 15 minutes.
# A machine without one of the strangers leaves out his tables and says so. The outside bot's tables alone, if too few machines hold it: ONLY=outside MACHINE=K/N.
# SEVERAL=1 in front of every line (README.md, "Several files"; only after the lab's yes): one arm more, four-flopturn, big-tree and near asked together (`adviser-form=mean`), on evenings of
# its own (FROM=400), in a folder and packs of its own. It needs all three. SEVERAL=four-flopturn+big-tree: without near.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, ADVISER, ADVISER_CARDS, SECOND_ADVISER and SECOND_ADVISER_CARDS or neither, and any of SMALL, SECOND with their _CARDS (any files; BIG and BIG_CARDS for SEVERAL; PATCH too, if there is one), BOT=blueprint:FILE?tables=DIR&read=... in the outside bot's place, BIN, REMOTE, SIZE, HANDS, ROUNDS, CLOCK.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
[ "${SEVERAL:-}" != 1 ] || SEVERAL=four-flopturn+big-tree+near
J=docs/research/runs/strong_map/kit; OWN=two-files${SEVERAL:+-several}-2; ROWS=$J/rows${SEVERAL:+-several}-2      # rows/ and ~/two-files are those of the first kit (ce63a8097), which plays other hands: never read here
export W="${W:-$HOME/$OWN}"; export OUT="$W/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "strong_map/kit/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "blocks at each table: $(for t in second small think bot; do echo -n "$t $(ls "$OUT" | grep -c "^$t-[0-9]*.jsonl$"), "; done)now $(date -u +%H:%M) UTC"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs && { echo "IT STILL RUNS"; exit 1; }; rm -f "$OUT"/*.part; say "stopped on purpose. The start line goes on"; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/8"
[ -z "${ONLY:-}" ] || [ "$ONLY" = outside ] || fail "ONLY=outside, or nothing"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T06:00Z"
case "${SEVERAL:-}" in "") ;; four-flopturn+big-tree|four-flopturn+big-tree+near) FROM=${FROM:-400}; export SEVERAL FROM;; *) fail "SEVERAL=1, or four-flopturn+big-tree";; esac
[[ "${FROM:-0}" =~ ^[0-9]{1,4}$ ]] || fail "FROM=200, or nothing"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
PACK=${ONLY:-machine}; export COMMIT MACHINE BRANCH

KEEP=refs/kit/$OWN; PACK=$ROWS/$PACK-$M-of-$N.tar.xz
branch() { # what the branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$BRANCH:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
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
cards() { # NAME SHA256 BUILD...: the folder with the card groups, built if it isn't there (k200: about 20 minutes). SHA256: the river table's, or `flop:` and the flop table's
  local name=$1 sha=${2#flop:} what=river d; [ "$sha" = "$2" ] || what=flop; shift 2
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$HOME/told-alone/cards/$name" "$HOME/real-cheat/cards/$name" "$HOME/two-files/cards/$name" "$W/cards/$name"; do [ -f "$d/$what.abs" ] && [ "$(sha256sum "$d/$what.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/$what.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  for old in "$HOME/two-files" "$HOME/two-files-2" "$HOME/two-files-several-2"; do
    [ "$W" = "$old" ] || ! [ -s "$old/pid" ] || ! { tr '\0' ' ' < "/proc/$(cat "$old/pid")/cmdline"; } 2>/dev/null | grep -q "strong_map/kit/play.sh run" ||
      fail "another kit of this kind still runs here, in $old. From its own tree: bash docs/research/runs/strong_map/kit/play.sh stop; and then this line again"
  done
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/two-files-tree-2 $COMMIT; and the start line from there"
  branch || fail "the branch $BRANCH can't be asked for"
  ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="TWO FILES AGREE, ${SEVERAL:+SEVERAL, }${ONLY:+$ONLY, }${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  unset SIZE HANDS CLOCK BOT SMALL SECOND PARTS LAST ROUNDS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  ADVISER=$(place "four-flopturn in its small form" 8fe20b00999dd0235ad81a3c37d8e41f8563e5831efa97cd3089cbf72e9b6ac1 ~/bots/four-flopturn/strategy.bps ~/bots/four-flopturn/*.bps) || stop "the second file, four-flopturn, is missing"
  ADVISER_CARDS=$(cards k200-flopturn flop:bdfcbdc2bd837cf3a97747e4e876e8a25e60a00c1527b8a06a92bba2557d1545 --flop 1000 --turn 550 --streets turn,flop --over "$FIVE_CARDS") || stop "the cards of four-flopturn are missing"
  BOT=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/bots/outside/*.plcp) && BOT_CARDS=${BOT%/*}/buckets-200 && [ -d "$BOT_CARDS" ] || { BOT=; say "WITHOUT the outside bot: its tables are left out"; }
  [ -n "$BOT" ] || [ -z "${ONLY:-}" ] || stop "the outside bot is missing"
  # An hour's practice never gives the same file twice, so there is no sha256 to check it against: it goes into the rows.
  SECOND_ADVISER=${SECOND_ADVISER:-$HOME/bots/near/near.bps} SECOND_ADVISER_CARDS=${SECOND_ADVISER_CARDS:-$HOME/abstraction/k60n}
  [ -s "$SECOND_ADVISER" ] && [ -s "$SECOND_ADVISER_CARDS/river.abs" ] && [ -s "$SECOND_ADVISER_CARDS/turn.abs" ] && [ -s "$SECOND_ADVISER_CARDS/flop.abs" ] || { SECOND_ADVISER=; say "WITHOUT near: that arm is left out"; }
  BIG= BIG_CARDS=
  if [ -n "${SEVERAL:-}" ]; then
    BIG=$(place "big-tree in its small form" 05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c ~/bots/big-tree/strategy.bps ~/bots/big-tree/*.bps) || stop "big-tree is missing"
    BIG_CARDS=$FIVE_CARDS      # the two have the same card groups (exam/thinker/FROZEN_FIVE.md)
  fi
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
# The thinking, today's and with the second file asked: they differ in the one word alone.
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$FILE"
# Each arm is today's bot with a second file, less today's bot; all arms on the same cards.
sha() { sha256sum "$1" | cut -d ' ' -f 1; }
NAMES=(four-flopturn) SHAS=("$(sha "$ADVISER")") MORE=("adviser=$ADVISER?tables=$ADVISER_CARDS&")
[ -z "${SECOND_ADVISER:-}" ] || { NAMES+=(near); SHAS+=("$(sha "$SECOND_ADVISER")"); MORE+=("adviser=$SECOND_ADVISER?tables=$SECOND_ADVISER_CARDS&"); }
if [ -n "${SEVERAL:-}" ]; then
  more="${MORE[0]}adviser-and=$BIG?tables=$BIG_CARDS&adviser-form=mean&" its=${SHAS[0]}+$(sha "$BIG")
  [[ $SEVERAL != *near ]] || [ -n "${SECOND_ADVISER:-}" ] || stop "near is missing. Without it: SEVERAL=four-flopturn+big-tree"
  [[ $SEVERAL != *near ]] || { more+="adviser-and=$SECOND_ADVISER?tables=$SECOND_ADVISER_CARDS&"; its+=+${SHAS[1]}; }
  NAMES+=(several); MORE+=("$more"); SHAS+=("$its")
fi
ARMS=; for more in "${MORE[@]}"; do ARMS+="${ARMS:+,}more:both:$COUNCIL|over:$more$THINK than both:$COUNCIL|over:$THINK"; done
# Who the second files are goes into the rows; a machine that has other ones than the rows from before doesn't play on.
who=$(for i in "${!NAMES[@]}"; do echo "{\"arm\":$i,\"name\":\"${NAMES[i]}\",\"sha256\":\"${SHAS[i]}\"}"; done)
[ ! -s "$OUT/advisers.jsonl" ] || [ "$(cat "$OUT/advisers.jsonl")" = "$who" ] || stop "the rows from before have other second files"
echo "$who" > "$OUT/advisers.jsonl"
declare -A HIS=([bot]="${BOT:+plcp:$BOT?tables=${BOT_CARDS:-}}" [small]="${SMALL:+blueprint:$SMALL?tables=${SMALL_CARDS:-}&$O}" [second]="${SECOND:+blueprint:$SECOND?tables=${SECOND_CARDS:-}&$O}")
[[ "${BOT:-}" != blueprint:* ]] || HIS[bot]=$BOT      # of the try alone: any file of ours in its place

# The clock first, on machine 1 alone: 30 hands, one move after the other, with nothing else running.
clock() {
  local s=1321981 n=${CLOCK:-30} f=$OUT/clock w i more; [ -z "${PRACTICE:-}" ] || s=1322001
  [ -z "${ONLY:-}" ] && [ "$M" = 1 ] && [ ! -s "$f-${NAMES[-1]}.jsonl" ] || return 0
  "$BIN/examples/think_clock" spots "over:$THINK" "$s" "$n" "$W/spots.jsonl" 2>> "$W/clock.txt" || return 1
  for w in today "${NAMES[@]}"; do
    [ -s "$f-$w.jsonl" ] && continue
    more=; for i in "${!NAMES[@]}"; do [ "${NAMES[i]}" != $w ] || more=${MORE[i]}; done
    "$BIN/examples/think_clock" play "over:$more$THINK" "$W/spots.jsonl" - 0 "$n" 1 > "$f-$w.part" 2>> "$W/clock.txt" && mv "$f-$w.part" "$f-$w.jsonl" || return 1
  done; }
# The blocks, in one list for all machines: WHAT:SEED:FIRST:COUNT. The two noisy tables every round, the quiet ones (the outside bot, and the thinkers, who take the longest) every other round.
blocks() {
  local r x=${SIZE:-4} s=1321982; [ -z "${PRACTICE:-}" ] || s=1322002
  for ((r = ${FROM:-0}; r < ${FROM:-0} + ${ROUNDS:-400}; r++)); do
    if [ "${ONLY:-}" = outside ]; then echo "bot:$s:$((61000 + x * r)):$x"; continue; fi
    echo "second:$((s + 1)):$((1000 + x * r)):$x"; echo "small:$((s + 2)):$((1000 + x * r)):$x"
    if ((r % 2)); then echo "think:$((s + 3)):$((1000 + x * r)):$x"; else echo "bot:$s:$((1000 + x * r)):$x"; fi
  done
}
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
wrong=; clock || { wrong="the clock"; say "THE CLOCK DIDN'T RUN: $(tail -c 150 "$W/clock.txt" | tr '\n' ' ')"; }
i=0 have=0 due=0 longest=0; say "it plays until $(date -u -d "@$end" +%FT%H:%MZ) at the latest"
while IFS=: read -r what seed first count; do
  mine=$(((i + i / N) % N + 1)); i=$((i + 1)); [ $mine = "$M" ] || continue        # of every N blocks each machine gets one, and each time the next, so that no table hangs on one machine
  f=$OUT/$what-$first
  case $what in
    think) table="minds:over:$THINK";;       # our own bot with its council shut, which among five of its kind it is
    *) table="strong:${HIS[$what]}"; [ -n "${HIS[$what]}" ] || continue;;
  esac
  due=$((due + 1))
  [ ! -s "$f.jsonl" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $((at + longest)) -lt "$end" ] || continue
  for again in 1 2; do
    "$BIN/examples/forks" --plain "$FILE" --arms "$ARMS" --seed "$seed" --table "$table" --first "$first" --count "$count" --hands "${HANDS:-150}" --pairs 150 --ways all --own-parts "${PARTS:-40}" --last-cards "${LAST:-24}" --each no --threads 4 > "$f.part" 2> "$f.txt" < /dev/null
    [ $? = 0 ] && [ -s "$f.part" ] && mv "$f.part" "$f.jsonl" && break
  done
  if [ -s "$f.jsonl" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f") $(($(date +%s) - at)) s" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; rm -f "$f.part"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done < <(blocks)
all="ALL ITS ROWS ARE THERE, $have blocks"; [ $have = $due ] || all="ITS TIME IS OVER, $have OF ITS $due BLOCKS ARE THERE. The start line goes on"
say "over: $all"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $all$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
