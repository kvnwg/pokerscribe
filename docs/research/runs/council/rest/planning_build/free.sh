#!/bin/bash
# Planning ahead (../PLANNING_BUILD.md) on the real file, one of N free machines (4 cores, 15 GB of memory), $0. Made from ../climb/free.sh.
#   COMMIT=... MACHINE=3/8 BRANCH=claude/my-own bash docs/research/runs/council/rest/planning_build/free.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/rest/planning_build/free.sh look                                              what it is doing
# Of every eight machines 1 to 5 play B without and with the plan at one table each: formula, amateur, learned, folk, gut. 6 to 8 play what explains it at formula, amateur, learned.
# From the ninth on the same again on later rounds, so no session is played twice by the same form.
# WORDS='draws=real' in front: those words in both forms of the pair. AHEAD=12:2: how it asks again. The same words in front whenever the line goes on after a stop.
# It builds one program, checks the file and its card groups against their sha256, plays whole rounds of 8 sessions (play.sh) and pushes the rows UNREAD to BRANCH every 15 minutes. After MINUTES (90) it begins no new round.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS (any file), ROOM (the program) and, if you like, REMOTE.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/rest; ROWS=$J/planning_build/rows
export W="${W:-$HOME/planning-real}"; OUT=$W/out; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "free.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; ls "$OUT"/build/*.csv 2>/dev/null | wc -l | sed 's/$/ rounds whole/'; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] && [ "$N" -le 20 ] || fail "MACHINE=3/8"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH WORDS="${WORDS:-}" AHEAD="${AHEAD:-12:2}"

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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/real-cheat/cards/$name" "$HOME/thinker-exam/cards/$name" "$HOME/told-alone/cards/$name" "$HOME/climb-real/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/planning_build/play.sh $J/planning_build/free.sh || fail "the programs here aren't those of $COMMIT"
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/planning_build/free.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; ALL=(formula amateur learned folk gut formula amateur learned); K=$(((M - 1) % 8)); TABLE=${ALL[$K]}; PART=bot; [ $K -lt 5 ] || PART=why; FROM=$((100 + (M - 1) / 8 * 40)); NAME="PLANNING AHEAD, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p council --example room) || stop "the engine didn't build"
  ROOM=$PWD/engine/target/release/examples/room
else export SMALL=1; fi
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
say "it plays $TABLE ($PART) from round $FROM on, ahead=$AHEAD, words: ${WORDS:-none}"; until=$(($(date +%s) + ${MINUTES:-90} * 60)); wrong=
for again in 1 2; do FROM=$FROM PART=$PART OUT=$OUT bash $J/planning_build/play.sh $TABLE "$FIVE" "$FIVE_CARDS" "$ROOM" $until >> "$W/said-$TABLE.txt" 2>&1 < /dev/null && { wrong=; break; } || { wrong=$(tail -c 200 "$W/said-$TABLE.txt" | tr '\n' ' '); say "CRASHED: $wrong"; }; done
have=$(ls "$OUT"/build/*.csv 2>/dev/null | wc -l); cp "$W/steps.txt" "$OUT/steps.txt"; say "its time is over: $have rounds"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have rounds of $TABLE, $PART$([ -z "$wrong" ] || echo ", AND THEN IT CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
