#!/bin/bash
# README.md here, "On more machines": what the calm cheat in costume keeps at tonight's told form if he knows our plans. One of N free machines (4 cores), $0.
#   COMMIT=... MACHINE=1/4 STRANGERS="small" BRANCH=claude/my-own bash docs/research/runs/council/alone/told_cheat/third/more.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/told_cheat/third/more.sh look      what it is doing
#   bash docs/research/runs/council/alone/told_cheat/third/more.sh stop      ends it now and pushes the whole blocks that are there
# It builds `fill` from commit BASE with ahead.patch, checks the files and the card groups against their sha256, plays evenings until MINUTES (90) are over, and pushes the rows UNREAD to BRANCH every 15 minutes.
# STRANGERS: who else sits at the table, a block each in turn: small (he wears `small`), bot (the outside bot) or second (he wears `second`). Machines with the same list are a group: MACHINE counts within it.
# A block is EACH (8) evenings of 300 hands, first at the told form that plans, then the same evenings at our best bot untold. Made from ../../../rest/planning_cheat_real/strike.sh.
# The try: PRACTICE=1 with REMOTE, EACH, BLOCKS and any of the files' places (FIVE, FIVE_CARDS, SMALL, SMALL_CARDS), BIN.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone/told_cheat/third; ROWS=$J/more; BASE=24e27782a4812526ce035d5f2d4ff98b7b91c9e0
export W="${W:-$HOME/costume-more}" OUT="${W:-$HOME/costume-more}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "more.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  touch "$W/end"; [ ! -s "$W/playing" ] || kill "$(cat "$W/playing")" 2>/dev/null; echo "It ends and pushes its whole blocks; look in a minute."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=1/4"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
STRANGERS=${STRANGERS:-small}; export COMMIT MACHINE BRANCH STRANGERS; PACK=$ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz

# Our commit and the machine's own branch in one history, without force. Older work of the branch, and what another job put on its tip, stays in the history and out of the tree.
same() { git diff --quiet "$COMMIT" "$1" -- $J/more.sh $J/ahead.patch 2>/dev/null; }
join() {
  { git merge-base --is-ancestor "$COMMIT" HEAD && same HEAD; } || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
  ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
  if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD && same FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
  else git merge -q -s ours --no-ff --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
}
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  f=$PACK
  tar -C "$OUT" --exclude='*.part' --exclude='*.moves.csv' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/pack" || { say "the rows couldn't be packed"; exit 1; }
  for wait in 2 4 8 16 0; do
    mkdir -p $ROWS; cp "$W/pack" $f; git add -f $f; git commit -qm "$1" --allow-empty -- $f 2>> "$W/push.txt"
    git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$(git rev-parse HEAD)" ] && [ "$(git hash-object "$W/pack")" = "$(git rev-parse -q --verify "HEAD:$f")" ] && exit 0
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
  for d in "$HOME/abstraction/$name" "$HOME"/*/cards/"$name" "$HOME"/*/"$name" "$HOME"/bots/*/"$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd "$W/code/engine" && cargo build -q --release --target-dir "$W/target" -p abstraction && "$W/target/release/abstraction-build" build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  for n in $STRANGERS; do case $n in small|second|bot);; *) fail "nobody is called $n: small, second or bot";; esac; done
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over" "$W/end"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  for c in "$COMMIT" $BASE; do git cat-file -e "$c^{commit}" 2>/dev/null || git fetch -q origin "$c" || fail "commit $c can't be fetched"; done
  join; git diff --quiet "$COMMIT" HEAD -- $J/more.sh $J/ahead.patch || fail "the programs here aren't those of $COMMIT"
  # The rows of an earlier start, wherever the branch's history holds them: another job's start takes them off its tip.
  if [ ! -e "$PACK" ]; then for c in $(git log --full-history --format=%H HEAD -- "$PACK" 2>/dev/null); do git cat-file -e "$c:$PACK" 2>/dev/null && { mkdir -p $ROWS; git show "$c:$PACK" > "$PACK"; break; }; done; fi
  [ ! -e "$PACK" ] || tar -xJf "$PACK" -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  ! ls "$OUT"/*/done > /dev/null 2>&1 || [ "$(cat "$OUT/settings" 2>/dev/null)" = "$MACHINE $STRANGERS" ] || fail "this machine has rows of another share: $(cat "$OUT/settings" 2>/dev/null). Another W= for these"
  echo "$MACHINE $STRANGERS" > "$OUT/settings"
  setsid nohup bash $J/more.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE ($STRANGERS): started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="THE COSTUME ON MORE MACHINES, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N ($STRANGERS)"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${BIN:-}" ]; then      # the engine of tonight's forms with what this page adds for measuring
  [ -e "$W/code/engine" ] || { git worktree prune; git worktree add -q --detach "$W/code" $BASE; } || stop "commit $BASE can't be laid out"
  (cd "$W/code" && [ "$(git rev-parse HEAD)" = $BASE ] && git reset -q --hard && git clean -qfd engine) && git -C "$W/code" apply "$PWD/$J/ahead.patch" || stop "ahead.patch doesn't fit"
  (cd "$W/code/engine" && cargo build -q --release --target-dir "$W/target" -p council --example fill) || stop "the engine didn't build"
  BIN=$W/target/release/examples/fill
fi
O=never-all-in+near-all-in
file_of() { # NAME: the file in the words of a council's name, checked to the byte
  local f t
  case $1 in
  five) f=${FIVE:-$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps)} && t=${FIVE_CARDS:-$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200)} && echo "$f?tables=$t&read=$O+tiny-first&map=1";;
  small) f=${SMALL:-$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps)} && t=${SMALL_CARDS:-$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1)} && echo "$f?tables=$t&read=$O&map=1";;
  second) f=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) && t=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) && echo "$f?tables=$t&read=$O&map=1";;
  bot) f=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/bots/outside/B-small.plcp ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/told-exam/B/B-small.plcp ~/exam-four-rows/B/B-small.plcp) && [ -d "${f%/*}/buckets-200" ] && echo "plcp:$f?tables=${f%/*}/buckets-200&map=1";;
  esac; }
suit_of() { [ "$1" = small ] && echo small || echo second; }
OURS=$(file_of five) || stop "five or its cards are missing"
declare -A IS
for n in $STRANGERS; do for x in $n $(suit_of $n); do [ -n "${IS[$x]:-}" ] || IS[$x]=$(file_of $x) || stop "$x is missing, or it is another form of it"; done; done
# Our best bot's own words, the told form of the exam (what he takes it for in the play-outs that price our moves: the same without planning), and our best bot untold.
OWN='salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03'
PLAIN="$OWN&shared=off&rise=0&door=0.02&fits=10:0.3&shout=1"; TOLD="$PLAIN&ahead=12:2&trust=10:0.3"; UNTOLD="$OWN&rise=0.02&log=on"
EACH=${EACH:-8}; seed=1321783; [ -z "${PRACTICE:-}" ] || seed=1321820
[ -n "${PRACTICE:-}" ] || [ "$EACH" = 8 ] || stop "EACH is for the try"

form() { # FOLDER STRANGER FIRST WORDS...: EACH evenings at one form
  local to=$1 x=${IS[$2]} suit=${IS[$(suit_of $2)]} first=$3; shift 3
  [ ! -s "$to.csv" ] || return 0
  rm -rf "$to.part"; mkdir -p "$to.part"
  "$BIN" --file "$OURS" --strangers "$x;$x;$x;$x" --unknown 1 --who cloak:trap-all:0:0.3 --suit "$suit" --seed $seed --first $first --sessions $EACH --threads 4 --line 10:0.3 --price 8 "$@" --to "$to.part" & echo $! > "$W/playing"
  wait $! && python3 $J/pack.py "$to.part" "$to.small.part" bits && mv "$to.small.part/cloak_trap-all_0_0.3.csv" "$to.csv" && rm -rf "$to.part" "$to.small.part"; }
block() { # STRANGER FIRST
  local f=$OUT/$1-$(printf %04d $2); mkdir -p "$f"
  form "$f/told" $1 $2 --council "$TOLD" --thinks "$TOLD" --quick "$PLAIN" --sample 60 && form "$f/untold" $1 $2 --council "$UNTOLD"; }

(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
read -ra who <<< "$STRANGERS"; have=0 longest=0 wrong=; say "it plays"
# Fresh evenings, from the 100th on beside each stranger; every machine of a group plays every Nth block. The clock or a stop, never a figure, says where the list ends.
for ((r = 0; r < ${BLOCKS:-10000}; r++)); do
  his=${who[r % ${#who[@]}]}; case $his in small) at=100;; bot) at=1100;; second) at=2100;; esac
  first=$((at + EACH * (r / ${#who[@]} * N + M - 1))); f=$OUT/$his-$(printf %04d $first)
  [ ! -s "$f/done" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ ! -e "$W/end" ] && [ $(((at - from + longest) / 60)) -lt "${MINUTES:-90}" ] || break
  for again in 1 2; do block $his $first > "$W/$(basename "$f").txt" 2>&1 && date -u +%FT%TZ > "$f/done" && break; [ ! -e "$W/end" ] || break; done
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
  if [ -s "$f/done" ]; then have=$((have + 1)); say "$(basename "$f"): $EACH evenings in $took s"
  elif [ ! -e "$W/end" ]; then wrong="$(basename "$f"): $(tail -c 150 "$W/$(basename "$f").txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
done
say "it ends: $have blocks, $((have * EACH)) evenings"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $((have * EACH)) evenings$([ -z "$wrong" ] || echo ", ONE BLOCK CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
