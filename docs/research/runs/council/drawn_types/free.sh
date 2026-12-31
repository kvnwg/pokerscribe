#!/bin/bash
# Step 3 of README.md, the drawn types in chips, on the real file `five`: one of N shares of about two hours on a free machine (4 cores, 15 GB of memory), $0.
#   C=<the commit>; git fetch -q origin $C && git checkout -q --detach $C && COMMIT=$C MACHINE=1/16 BRANCH=claude/my-own bash docs/research/runs/council/drawn_types/free.sh
# starts it detached and comes back at once. The same line goes on after any stop or pause, also when the branch had other jobs in between or the container is a new one: it finds its old rows in the branch's history.
#   bash docs/research/runs/council/drawn_types/free.sh pause                                            lets the block that plays end, pushes the rows and stops (at most 6 minutes)
#   bash docs/research/runs/council/drawn_types/free.sh look                                              what it is doing (with PRACTICE=1 or TRY=1 in front if it was started so)
# Every machine needs `five` with its mend, `small` and `second`. A stranger who is missing only leaves out his own tables.
# It builds one program, checks the files and their card groups against their sha256, plays blocks of 16 sessions (play.sh) and pushes the rows UNREAD to BRANCH every 15 minutes. After MINUTES (150) it begins no new block. Its last headline says "ALL ITS ROWS ARE THERE" only when the share is whole.
# PRACTICE=1: the practice evening of the page, on its own cards, which may be read. The try: TRY=1 with FIVE, FIVE_CARDS, MEND, SMALL_FILE, SMALL_CARDS, SECOND_FILE, SECOND_CARDS (any files), ROOM (the program) and, if you like, REMOTE, MINUTES, EVERY.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/drawn_types; PROGRAMS="engine $J/play.sh $J/free.sh"; ROWS=$J/rows${PRACTICE:+-practice}${TRY:+-try}      # practice and tries never lie among the counted rows
export W="${W:-$HOME/drawn-types-real${PRACTICE:+-practice}${TRY:+-try}}"; OUT=$W/out; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "free.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; ls "$OUT"/*.csv 2>/dev/null | wc -l | sed 's/$/ blocks whole/'; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = pause ]; then
  runs || { echo "It doesn't run."; exit 1; }
  touch "$W/pause"; echo "It ends after the block that plays, and pushes. Then steps.txt in $W says DONE AND PUSHED."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] && [ "$N" -le 63 ] || fail "MACHINE=1/16"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH

# Our commit and the machine's own branch in one history, without force. What plays is the commit to the letter: older work of the branch stays in the history and out of the tree.
# A branch that had another job since then holds this commit, too, but that job's programs: then ours come back, and its work stays in the history.
ours() { git merge-base --is-ancestor "$COMMIT" "$1" && git diff --quiet "$COMMIT" "$1" -- $PROGRAMS; }
join() {
  ours HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
  ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
  if ours FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
  else git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
}
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  mkdir -p $ROWS; f=$ROWS/machine-$M-of-$N.tar.xz
  tar -C "$OUT" --exclude='*.part' -cJf "$W/rows.part" . && mv "$W/rows.part" $f || { say "the rows couldn't be packed"; exit 1; }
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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/real-cheat/cards/$name" "$HOME/thinker-exam/cards/$name" "$HOME/told-alone/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over" "$W/pause"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- $PROGRAMS || fail "the programs here aren't those of $COMMIT"
  pack=$ROWS/machine-$M-of-$N.tar.xz; [ -e $pack ] || for y in $(git log --full-history --format=%H HEAD -- $pack); do      # the newest pack, if a job in between took it off the tip
    git cat-file -e "$y:$pack" 2>/dev/null && { git show "$y:$pack" > "$W/before.tar.xz"; pack=$W/before.tar.xz; break; }; done
  [ ! -e $pack ] || tar -xJf $pack -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; NAME="THE DRAWN TYPES, ${TRY:+TRY, }${PRACTICE:+PRACTICE, }SHARE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
RULES="&read=never-all-in+near-all-in"
if [ -z "${TRY:-}" ]; then
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  MEND=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend of five is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  SMALL_FILE=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/small/strategy.bps ~/bots/stranger/*.bps ~/bots/small/*.bps) &&
    SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || { SMALL_FILE=; say "WITHOUT small"; }
  SECOND_FILE=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) &&
    SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || { SECOND_FILE=; say "WITHOUT second"; }
  (cd engine && cargo build -q --release -p council --example room) || stop "the engine didn't build"
  ROOM=$PWD/engine/target/release/examples/room
fi; export TRY="${TRY:-}" PRACTICE="${PRACTICE:-}"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
export ROOM OUT MEND FILE="$FIVE?tables=$FIVE_CARDS" SMALL="${SMALL_FILE:+$SMALL_FILE?tables=$SMALL_CARDS$RULES}" SECOND="${SECOND_FILE:+$SECOND_FILE?tables=$SECOND_CARDS$RULES}"
say "it plays"; wrong=; bash $J/play.sh "$MACHINE" $(($(date +%s) + ${MINUTES:-150} * 60)) >> "$W/said-play.txt" 2>&1 < /dev/null || wrong=$(grep CRASHED "$OUT/steps.txt" | tail -1 | cut -c 1-160)
have=$(ls "$OUT"/*.csv 2>/dev/null | wc -l); cp "$W/steps.txt" "$OUT/kit-steps.txt"; end="ALL ITS ROWS ARE THERE"; [ "$(tail -n 1 "$OUT/steps.txt" | cut -d ' ' -f 2-)" = ended ] || end="NOT WHOLE YET, the same line goes on; rows, unread"; [ ! -e "$W/pause" ] || end="PAUSED, $end"
say "it ends: $have blocks, $end"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $end, $have blocks$([ -z "$wrong" ] || echo ", BUT: $wrong")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
