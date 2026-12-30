#!/bin/bash
# The realistic cheat on the real files (REAL_FILES.md), one of N free machines: 4 cores, 15 GB of memory. $0. His file is `second`, ours is `five`.
#   COMMIT=... MACHINE=3/7 BRANCH=claude/my-own bash docs/research/runs/council/bold/real_cheat/stranger.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/bold/real_cheat/stranger.sh look                                              what it is doing
# It builds the programs, checks both files and both sets of cards against their sha256, plays its share for an hour at most (MINUTES), and pushes the rows UNREAD to BRANCH every 15 minutes.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, SECOND, SECOND_CARDS (any files), BIN, REMOTE, DEALS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/bold/real_cheat
export W="${W:-$HOME/real-cheat}" OUT="${W:-$HOME/real-cheat}/out"
ROWS=$J/rows; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "stranger.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 3 "$W/steps.txt"; tail -n 1 "$OUT/cheat-steps.txt" 2>/dev/null; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] && [ "$N" -ge 3 ] || fail "MACHINE=3/7, with 3 machines or more"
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
push() ( # HEADLINE. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  mkdir -p $ROWS; f=$ROWS/machine-$M-of-$N.tar.xz
  tar -C "$OUT" --exclude='*.part' --exclude='*.txt2' --exclude='*.odds2' --exclude='notes/*.txt' --exclude='notes/*.his' -cJf "$W/rows.part" . 2>> "$W/push.txt"; [ $? -le 1 ] && mv "$W/rows.part" $f || { say "the rows couldn't be packed"; exit 1; }      # 1: a file grew meanwhile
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
cards() { # NAME RIVER_SHA256 BUILD...: the folder with the card groups, built if it isn't there (about 20 minutes)
  local name=$1 sha=$2 d; shift 2
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/run.sh $J/read.py $J/stranger.sh $J/../safety || fail "the programs here aren't those of $COMMIT"
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/stranger.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; NAME="REAL CHEAT, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) || stop "second is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || stop "the cards of second are missing"
  (cd engine && cargo build --release -p council --example strike --example lone --example planner --example warm) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
export FILE=$FIVE TABLES=$FIVE_CARDS HIS=$SECOND HIS_TABLES=$SECOND_CARDS BIN TAG=his ONLY=his

# The share. Two machines play five of ours (the last two), the others one of ours beside weak players. What stands first matters most: the clock, never a figure, says where it ends.
share() {
  local k i=0 kind few=$((N - 2)) five=$((M - N + 1)) ways=today+fitted+trim
  if [ $five -ge 0 ]; then
    echo note; echo note:fitted
    for k in 0 8; do k=$((k + 4 * five)); echo plain:4:$k; for way in today trim fitted; do echo strikes:$way:$k:$((k + 4)); done; echo evening:five:$((2 * k)):$((2 * k + 8)); done
    return
  fi
  for ((k = 0; k < 32; k += 2)); do for kind in formula amateur learned; do
    [ $((i++ % few)) -ne $((M - 1)) ] || echo lone:$ways:$kind:$k:$((k + 2))
    [ $k -ne 6 ] && [ $k -ne 14 ] || [ $((i++ % few)) -ne $((M - 1)) ] || echo evening:$kind:$((k - 6)):$((k + 2)); done; done
}
from=$(date +%s); (while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
say "it plays: $(share | wc -l) steps, as many as fit into ${MINUTES:-60} minutes"
last=0; for step in $(share); do
  at=$(date +%s); [ $(((at - from + last) / 60)) -lt "${MINUTES:-60}" ] || { say "the hour is over before $step"; break; }
  bash $J/run.sh $step > /dev/null || say "$step: something went wrong"
  last=$(($(date +%s) - at))
done
grep -v ": 0$\|opened$\|ended$\|as before$" "$OUT/cheat-steps.txt" | tail -n 3 > "$W/wrong.txt"; [ ! -s "$W/wrong.txt" ] || say "NOT ALL WENT WELL: $(tail -n 1 "$W/wrong.txt")"
touch "$W/over"; for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE$([ ! -s "$W/wrong.txt" ] || echo ", BUT SOMETHING WENT WRONG: $(tail -n 1 "$W/wrong.txt" | cut -c 1-120)")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
