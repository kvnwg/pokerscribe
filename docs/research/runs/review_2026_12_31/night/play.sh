#!/bin/bash
# THE REVIEW'S NIGHT KIT (PLAN.md here): how much of our bots' lead is there among real people, without relatives, and before an unknown strong one? One of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=1/17 BRANCH=claude/my-own bash docs/research/runs/review_2026_12_31/night/play.sh       plays its share. It starts detached and comes back at once
#   bash docs/research/runs/review_2026_12_31/night/play.sh look       what it is doing (the share that was started last). "It runs." while it does, "ALL ITS ROWS ARE THERE" once they are pushed too
#   bash docs/research/runs/review_2026_12_31/night/play.sh stop       stops it: at most the block in play is lost
# The same start line goes on after any stop. It runs from a tree that holds COMMIT to the letter, and touches no other work of the machine: a push lays its rows on top of what BRANCH (at REMOTE, origin if it isn't named) holds, and nothing else.
# It checks the files against their sha256, fetches and unpacks the week bot, builds what it needs, plays its share (night.py) and ends, or when MINUTES (600) are over, counted anew after each start, or at UNTIL (2027-01-01T12:00Z). The rows go to BRANCH every 15 minutes, UNREAD.
# Another machine's share: its number in MACHINE, your own BRANCH, and ROWS_OF=claude/its-branch, whose rows are taken over. Each share has a folder of its own, ~/night-kit/5-of-17.
# It fits the queue (../../queue/README.md, "For whoever makes a job"): the line for jobs.txt stands in START.md.
# The lab's try: a HOME of its own, LAB=1 with FIVE, CARDS, MEND, WEEK (GROUPS@FILE), BIN, and any of HANDS, SHORT, RELATED, EVERY.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
fail() { echo "NOT STARTED: $*"; exit 1; }
J=docs/research/runs/review_2026_12_31/night; BASE=${HOME:?}/night-kit; mkdir -p "$BASE"
if [[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]]; then M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} W=$BASE/$M-of-$N; else W=$(cat "$BASE/now" 2>/dev/null) || { echo "Nothing was started here yet."; [ "${1:-}" = look ]; exit; }; fi
export W OUT="${W:?}/out"; KEEP=refs/kit/night-$(basename "$W"); mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$1/pid" ] && [ -r "/proc/$(cat "$1/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$1/pid")/cmdline" 2>/dev/null | grep -q "night/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "Share $(basename "$W"): $(ls "$OUT" | grep -c '\.jsonl$') of its $(cat "$W/due" 2>/dev/null || echo '?') blocks are there. Now $(date -u +%H:%M) UTC"; if runs "$W"; then echo "It runs."; elif [ -e "$W/pushed" ]; then echo "ALL ITS ROWS ARE THERE, and pushed."; else echo "IT DOESN'T RUN, and not all its rows are pushed: the start line again."; fi; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs "$W" || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs "$W" && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0      # a block that was in play is written over
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[ -n "${M:-}" ] && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/17"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T12:00Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH; PACK=$J/rows/machine-$M-of-$N.tar.xz

branch() { # what a branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$1") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$1:$KEEP"; else git update-ref "$KEEP" "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index                                       # not the tree's own
  for wait in 2 4 8 16 0; do
    branch "$BRANCH" 2>> "$W/push.txt" && git read-tree "$KEEP" && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p "$KEEP" -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
is() { [ -f "$1" ] && [ "$(sha256sum "$1" | cut -d ' ' -f 1)" = "$2" ]; }
place() { # WHAT SHA256 PLACE...: the first place that holds the very file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do is "$x" "$sha" && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # the 200 card groups of our file, built if they aren't here (about 20 minutes)
  local sha=2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 d
  for d in "$HOME/abstraction" "$HOME"/{pieces,told,braver,thinker}-exam/cards "$HOME"/{told-alone,real-cheat,two-files,two-files-2}/cards "$HOME"/panel-*/cards "$BASE/cards"; do is "$d/k200/river.abs" $sha && { echo "$d/k200"; return 0; }; done
  d=$BASE/cards/new-$(date +%s); mkdir -p "$BASE/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build --buckets 200 --threads 4 --out "$d") > "$W/cards.txt" 2>&1 &&
    is "$d/river.abs" $sha && mv "$d" "$BASE/cards/k200" && echo "$BASE/cards/k200" || { echo "the card groups came out wrong" >&2; return 1; }; }
week() { # the sealed week bot, out of the commit that sealed it (22 MB, into a repository of its own), and its card groups in two minutes
  local d=$BASE/week from=0acb8f3e46b171b4cbc70788d49f6f07dd60bfb1 at=docs/research/runs/week_bot/bot/weekbot.bin.xz play=c9f611e514ed819862ef6ca208357668fb1b09dec7fef705359fc7194234aeaf groups=7f6da186f6424c4d25b7d0e55f5224ad97d21414bf56c5f2aac4ca9e2f0de0a4 repo=.; mkdir -p "$d"
  is "$d/weekbot.bin" $play || {
    git cat-file -e $from:$at 2>/dev/null || { repo=$d/repo; git init -q "$repo" && { git -C "$repo" remote add origin "$(git remote get-url "${REMOTE:-origin}")" 2>/dev/null; git -C "$repo" fetch -q --depth 1 --filter=blob:none origin $from; }; } &&
      git -C "$repo" show $from:$at | xz -dc > "$d/weekbot.bin"; is "$d/weekbot.bin" $play; } || return 1
  is "$d/groups.bin" $groups || { (cd docs/research/runs/week_bot/bot && CARGO_TARGET_DIR=$d/target cargo build -q --release) && "$d/target/release/weekbot" groups "$d/groups.bin" && is "$d/groups.bin" $groups; } || return 1; }

if [ "${1:-}" != run ]; then
  ! runs "$W" || { echo "It runs already."; exit 0; }
  for old in "$BASE"/*-of-*/; do [ "${old%/}" = "$W" ] || ! runs "${old%/}" || fail "another share of this kit still runs here, in $old"; done
  [ -n "${LAB:-}" ] || ! pgrep -f "exam/pieces/(free.sh (run|wait)|pieces.py)|strong_map/.*/play.sh run" > /dev/null || fail "another kit still plays on this machine. This one starts when that is through"
  rm -f "${W:?}/over" "${W:?}/pushed"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/night-tree $COMMIT; and the start line from there"
  for from in ${ROWS_OF:-} "$BRANCH"; do      # what is there already, here or on a branch, isn't played again
    branch "$from" || fail "the branch $from can't be asked for"
    ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  done
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  echo "$W" > "$BASE/now"; for _ in $(seq 50); do runs "$W" && break; sleep 0.2; done      # whoever looks right after this line sees it run
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="NIGHT KIT, ${LAB:+LAB, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${LAB:-}" ]; then
  unset HANDS SHORT RELATED
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  MEND=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  CARDS=$(cards) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p exam --example forks --example evenings) || stop "the engine didn't build"
  week || stop "the week bot isn't here, or came out wrong"
  WEEK=$BASE/week/groups.bin@$BASE/week/weekbot.bin BIN=$PWD/engine/target/release/examples
fi
export FIVE MEND CARDS WEEK BIN PYTHONDONTWRITEBYTECODE=1
# Before anything else: the people at the tables are those of the older rows (two old bots that need no file, twenty evenings), and two hands of practice of every part. A file, a card group or a word that isn't right shows here.
[ -e "$W/works" ] || {
  "$BIN/evenings" --agent tag,lbr-call --table folk --players 1317844 --sessions 20 > "$W/same.txt" 2> "$W/first-said.txt" && python3 $J/night.py same "$W/same.txt" 2>> "$W/first-said.txt" &&
    python3 $J/night.py try > "$OUT/practice.txt.part" 2>> "$W/first-said.txt" && mv "$OUT/practice.txt.part" "$OUT/practice.txt" && touch "$W/works"; } || stop "the first hands didn't play: $(tail -c 200 "$W/first-said.txt" | tr '\n' ' ')"
python3 $J/night.py share "$M" "$N" > "$W/blocks" && [ -s "$W/blocks" ] || stop "no blocks"
wc -l < "$W/blocks" > "$W/due"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
wrong='' have=0 longest=0; say "it plays until $(date -u -d "@$end" +%FT%H:%MZ) at the latest"
while read -r what first count; do
  f=$OUT/$what.$first
  [ ! -s "$f.jsonl" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $((at + longest)) -lt "$end" ] || continue
  for again in 1 2; do python3 $J/night.py play "$what" "$first" "$count" < /dev/null > "$f.part" 2> "$f.txt" && [ "$(wc -l < "$f.part")" = "$count" ] && mv "$f.part" "$f.jsonl" && break; done
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
  if [ -s "$f.jsonl" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f") $took s" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; fi
done < "$W/blocks"
due=$(cat "$W/due"); all="ALL ITS ROWS ARE THERE, $have blocks"; [ "$have" = "$due" ] || all="NOT ALL, $have OF ITS $due BLOCKS ARE THERE. The start line goes on"
say "over: ${all,,}"; touch "$W/over"      # in small letters: nobody takes it for the end before it is pushed
for _ in $(seq 60); do push "$NAME: $all$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { [ "$have" != "$due" ] || touch "$W/pushed"; say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
