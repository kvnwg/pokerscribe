#!/bin/bash
# Step 3 of README.md, the drawn types in chips, on the real file `five`: one of N shares on a free machine (4 cores, 15 GB of memory), $0. The start line stands in README.md, "For the free machines".
#   COMMIT=... MACHINE=3/12 BRANCH=claude/my-own UNTIL=2026-12-31T14:30Z bash docs/research/runs/council/drawn_types/free.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/drawn_types/free.sh look       what it is doing: only how many blocks there are, never who wins
#   bash docs/research/runs/council/drawn_types/free.sh pause      lets the block that plays end, pushes the rows and stops (at most 6 minutes)
# It runs from a tree of its own that holds COMMIT to the letter, and touches no other work of the machine: a push lays the rows on top of what BRANCH holds, and nothing else.
# It builds one program, checks the files and their card groups against their sha256, plays blocks of 16 sessions (play.sh) and pushes the rows UNREAD to BRANCH every 15 minutes. At UNTIL, or after MINUTES (150) if there is none, it
# begins no new block. Every block is whole by itself, and whatever a machine leaves out, another one can play. A stranger who is missing (`small`, `second`) only leaves out his own tables.
# BACK=1 (one machine at most): from the last round backwards, so that it never meets the others before everything is played.
# PRACTICE=1: the practice round of the page, on its own cards, which may be read. TRY=1: tiny blocks with FIVE, FIVE_CARDS, MEND, SMALL_FILE, SMALL_CARDS, SECOND_FILE, SECOND_CARDS (any files), ROOM (the program). REMOTE and EVERY for tries, too.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/drawn_types; KIND=${PRACTICE:+-practice}${TRY:+-try}; ROWS=$J/rows$KIND      # practice and tries never lie among the counted rows
export W="${W:-$HOME/drawn-types-real$KIND}"; export OUT=$W/out; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "drawn_types/free.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; ls "$OUT"/*.csv 2>/dev/null | wc -l | sed 's/$/ blocks whole/'; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = pause ]; then
  runs || { echo "It doesn't run."; exit 1; }
  touch "$W/pause"; echo "It ends after the block that plays, and pushes. Then steps.txt in $W says DONE AND PUSHED."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] && [ "$N" -le 63 ] || fail "MACHINE=3/12"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2026-12-31T14:30Z"
export COMMIT MACHINE BRANCH

KEEP=refs/kit/drawn-types$KIND; PACK=$ROWS/machine-$M-of-$N${BACK:+-back}.tar.xz
branch() { # what the branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$BRANCH:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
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
cards() { # NAME RIVER_SHA256 BUILD...: the folder with the card groups, built if it isn't there (k200: about 20 minutes)
  local name=$1 sha=$2 d; shift 2
  for d in "$HOME/abstraction/$name" "$HOME"/{braver-exam,real-cheat,thinker-exam,told-alone,told-exam,two-files,two-files-2,two-files-several-2,smooth-real,drawn-types-real}"/cards/$name" "$W/cards/$name"; do
    [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  say "building the card groups $name" >&2; d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  rm -f "$W/over" "$W/pause"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/drawn-types-tree $COMMIT; and the start line from there"
  branch || fail "the branch $BRANCH can't be asked for"
  for y in $(git log --full-history --format=%H $KEEP -- "$PACK"); do      # the newest pack, also if a job in between took it off the tip
    git cat-file -e "$y:$PACK" 2>/dev/null && { git show "$y:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"; break; }; done
  setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-150} * 60))}; NAME="SIXTEEN TYPES, ${TRY:+TRY, }${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
RULES="&read=never-all-in+near-all-in"
if [ -z "${TRY:-}" ]; then
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  MEND=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend of five is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  SMALL_FILE=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/small/strategy.bps ~/bots/stranger/*.bps ~/bots/small/*.bps) &&
    SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || { SMALL_FILE=; say "WITHOUT small: its tables are left out"; }
  SECOND_FILE=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) &&
    SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || { SECOND_FILE=; say "WITHOUT second: its tables are left out"; }
  say "it builds"; (cd engine && CARGO_TARGET_DIR=$PWD/target cargo build -q --release -p council --example room) || stop "the engine didn't build"
  ROOM=$PWD/engine/target/release/examples/room
fi; export TRY="${TRY:-}" PRACTICE="${PRACTICE:-}" BACK="${BACK:-}"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
export ROOM OUT MEND FILE="$FIVE?tables=$FIVE_CARDS" SMALL="${SMALL_FILE:+$SMALL_FILE?tables=$SMALL_CARDS$RULES}" SECOND="${SECOND_FILE:+$SECOND_FILE?tables=$SECOND_CARDS$RULES}"
say "it plays until $(date -u -d "@$end" +%H:%M) UTC"; wrong=; bash $J/play.sh "$MACHINE" "$end" >> "$W/said-play.txt" 2>&1 < /dev/null || wrong=$(grep CRASHED "$OUT/steps.txt" | tail -1 | cut -c 1-160)
have=$(ls "$OUT"/*.csv 2>/dev/null | wc -l); cp "$W/steps.txt" "$OUT/kit-steps.txt"; last="ALL ITS ROWS ARE THERE"; [ "$(tail -n 1 "$OUT/steps.txt" | cut -d ' ' -f 2-)" = ended ] || last="ITS TIME IS OVER, rows, unread"; [ ! -e "$W/pause" ] || last="PAUSED, rows, unread"
say "it ends: $have blocks, $last"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $last, $have blocks$([ -z "$wrong" ] || echo ", BUT: $wrong")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
