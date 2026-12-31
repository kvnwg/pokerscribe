#!/bin/bash
# README.md here: what the saver (in a cheap costume until his credit under fits= lasts to the end, then he takes all he can) keeps at tonight's exam form of our best bot (next with deals=2 and margin=0.7) at three lines, and at `next` itself. Real files, one free machine (4 cores), $0.
#   COMMIT=... MACHINE=1/1 LIST="second:exam-0.1:6 small:next:2" BRANCH=claude/my-own bash docs/research/runs/council/alone/told_cheat/saver/play.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/told_cheat/saver/play.sh look      what it is doing
#   bash docs/research/runs/council/alone/told_cheat/saver/play.sh stop      ends it now and pushes the whole blocks that are there
# It builds the cheat's program from commit BASE (striker.patch), checks the files and the card groups against their sha256, plays blocks until UNTIL ("2027-01-01 07:30", UTC), and pushes the rows UNREAD every 15 minutes.
# LIST: what is played, in this order: WHO:FORM:BLOCKS. WHO else sits at the table, four of the same: small, bot (the outside bot), second. FORM: next, exam-0.2, exam-0.15, exam-0.1. A block is 16 evenings; every form of one WHO has the same cards from its first block on.
# Machines with the same list are a group: MACHINE counts within it. Made from ../dice/play.sh; one form after the other since 31 December, 20:40 UTC.
# The try: PRACTICE=1 with REMOTE and EACH.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone/told_cheat/saver; ROWS=$J/rows; BASE=fd0f6d12f
export W="${W:-$HOME/saver}" OUT="${W:-$HOME/saver}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "saver/play.sh run"; }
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
[ -n "${LIST:-}" ] || fail "LIST=... what is played"; JOBS=$(tr " " "\n" <<< "$LIST" | cut -d: -f1 | awk "!x[\$0]++" | xargs); export COMMIT MACHINE BRANCH LIST; PACK=$ROWS/machine-$M-of-$N${GROUP:+-$GROUP}.tar.xz; export GROUP="${GROUP:-}"

# Our commit and the machine's own branch in one history, without force. Older work of the branch, and what another job put on its tip, stays in the history and out of the tree.
same() { git diff --quiet "$COMMIT" "$1" -- $J/play.sh $J/striker.patch $J/saver-0.2.txt $J/saver-0.15.txt $J/saver-0.1.txt 2>/dev/null; }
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
  tar -C "$OUT" --exclude='*.part' --exclude='*.new' --exclude='*.moves.csv' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/pack" || { say "the rows couldn't be packed"; exit 1; }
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
  for n in $LIST; do [[ $n =~ ^(small|bot|second):(next|exam-0\.2|exam-0\.15|exam-0\.1):[0-9]+$ ]] || fail "$n in LIST isn't WHO:FORM:BLOCKS"; done
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over" "$W/end"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  for c in "$COMMIT" $BASE; do git cat-file -e "$c^{commit}" 2>/dev/null || git fetch -q origin "$c" || fail "commit $c can't be fetched"; done
  join; git diff --quiet "$COMMIT" HEAD -- $J/play.sh $J/striker.patch $J/saver-0.2.txt $J/saver-0.15.txt $J/saver-0.1.txt || fail "the programs here aren't those of $COMMIT"
  # The rows of an earlier start, wherever the branch's history holds them: another job's start takes them off its tip.
  if [ ! -e "$PACK" ]; then for c in $(git log --full-history --format=%H HEAD -- "$PACK" 2>/dev/null); do git cat-file -e "$c:$PACK" 2>/dev/null && { mkdir -p $ROWS; git show "$c:$PACK" > "$PACK"; break; }; done; fi
  [ ! -e "$PACK" ] || tar -xJf "$PACK" -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  ! ls "$OUT"/*/*.csv > /dev/null 2>&1 || [ "$(cat "$OUT/settings" 2>/dev/null)" = "$MACHINE" ] || fail "this machine has rows of another share: $(cat "$OUT/settings" 2>/dev/null). Another W= for these"
  echo "$MACHINE" > "$OUT/settings"
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE ($LIST): started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; NAME="THE SAVER ON THE REAL FILE, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N ($JOBS)"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ ! -x "$W/bin/striker" ] || [ "$(cat "$W/bin/from" 2>/dev/null)" != "$(sha256sum < $J/striker.patch)" ]; then      # today's engine with the cheat's own program
  mkdir -p "$W/bin"; [ -e "$W/code/engine" ] || { git worktree prune; git worktree add -q --detach "$W/code" $BASE; } || stop "commit $BASE can't be laid out"
  (cd "$W/code" && git reset -q --hard $BASE && git clean -qfd engine) && git -C "$W/code" apply "$PWD/$J/striker.patch" || stop "striker.patch doesn't fit"
  (cd "$W/code/engine" && cargo build -q --release --target-dir "$W/target" -p council --example fill) && cp "$W/target/release/examples/fill" "$W/bin/striker" || stop "the engine didn't build"
  sha256sum < $J/striker.patch > "$W/bin/from"
fi
O=never-all-in+near-all-in
FILE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) && CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "five or its cards are missing"
S=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) && T=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || stop "small or its cards are missing"
OURS="$FILE?tables=$CARDS&read=$O+tiny-first&map=1" small="$S?tables=$T&read=$O&map=1"
if [[ $JOBS == *bot* ]]; then
  B=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/bots/outside/B-small.plcp ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/told-exam/B/B-small.plcp ~/told-exam-safe/B/B-small.plcp ~/exam-four-rows/B/B-small.plcp) && [ -d "${B%/*}/buckets-200" ] || stop "the outside bot is missing"
  bot="plcp:$B?tables=${B%/*}/buckets-200&map=1"
fi
if [[ $JOBS == *second* ]]; then
  X=$(place second 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) && Y=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || stop "second or its cards are missing"
  second="$X?tables=$Y&read=$O&map=1"
fi
# `next` to the letter (../../../../exam/told/FROZEN_NEXT.md) but for the line, and the same without its plans: what he takes it for in the play-outs that price our moves. The exam's form adds its two words to both.
plain() { echo "salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:$1&shout=1&shared=off"; }
PLANS='&ahead=12:2&trust=10:0.2'
EACH=${EACH:-16} SEED=1322601
[ -z "${PRACTICE:-}" ] || SEED=1322640
[ -n "${PRACTICE:-}" ] || [ "$EACH" = 16 ] || stop "EACH is for the try"
run() { "$@" < /dev/null & echo $! > "$W/playing"; wait $!; }

evenings() { # STRANGER FIRST FOLDER FORM
  local x=${!1} form=$4 to=$3/$4 line thinks
  rm -rf "$to.part"; mkdir -p "$to.part"
  line=0.2; [ $form = next ] || line=${form#exam-}
  thinks=$(plain $line); [ $form = next ] || thinks="$thinks&deals=2&margin=0.7"
  run "$W/bin/striker" --file "$OURS" --strangers "$x;$x;$x;$x" --who fits:trap-quiet:plan:D --plan "$J/saver-$line.txt" --seed $SEED --first $2 --sessions $EACH --threads 4 --council "$thinks$PLANS" --thinks "$thinks" --mind 60 --sample 6 --to "$to.part" || return 1
  python3 -I $J/read.py keep "$to.part" $line "$to.csv" && rm -rf "$to.part"; }

(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
have=0 wrong=; declare -A LONG; end=$(date -u -d "${UNTIL:-2027-01-01 07:30}" +%s); say "it plays until $(date -u -d @$end +%F\ %H:%M) UTC"
# Every machine of a group plays every Nth block. The list, the clock or a stop says where it ends, never a figure.
for n in $LIST; do
  IFS=: read -r job form blocks <<< "$n"; case $job in small) at=0;; bot) at=1000;; second) at=2000;; esac
  for ((r = 0; r < blocks; r++)); do
    first=$((at + EACH * (r * N + M - 1))); f=$OUT/$job-$(printf %04d $first); name=$job-$first-$form
    [ ! -s "$f/$form.csv" ] || { have=$((have + 1)); continue; }
    now=$(date +%s); [ ! -e "$W/end" ] || break 2
    [ $((now + ${LONG[$job]:-600})) -lt $end ] || break
    mkdir -p "$f"
    for again in 1 2; do evenings $job $first "$f" $form > "$W/$name.txt" 2>&1 && break; [ ! -e "$W/end" ] || break; done
    took=$(($(date +%s) - now)); LONG[$job]=$took
    if [ -s "$f/$form.csv" ]; then have=$((have + 1)); say "$name: $EACH in $took s"
    elif [ ! -e "$W/end" ]; then wrong="$name: $(tail -c 150 "$W/$name.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
  done
done
say "it ends: $have blocks"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE BLOCK CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
