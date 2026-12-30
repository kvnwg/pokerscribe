#!/bin/bash
# The storms round on the real file (README.md): what a cheat wins who acts wild for 100 hands and then strikes, from today's council, from A and from B. One of N free machines (4 cores, 15 GB of memory), $0, an hour.
#   COMMIT=... MACHINE=3/16 BRANCH=claude/my-own bash docs/research/runs/council/alone/storms/storms_real.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/storms/storms_real.sh look                                                what it is doing
# It builds three programs, checks the file and its card groups against their sha256, plays its share (shares.py) and pushes the rows UNREAD to BRANCH every 15 minutes. After MINUTES (80) it begins nothing new.
# ONLY="strangers:trim:0 strangers:trim:4": these blocks and no others, whatever its share is and whether they are marked as done.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS (any file), and if you like SECOND, SECOND_CARDS, BIN, REMOTE.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone/storms; ROWS=$J/rows
export W="${W:-$HOME/storms-real}"; OUT=$W/out; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "storms_real.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/16"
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
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  mkdir -p $ROWS; f=$ROWS/machine-$M-of-$N.tar.xz
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" $f || { say "the rows couldn't be packed"; exit 1; }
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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$HOME/told-alone/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/storms_real.sh $J/shares.py $J/../safer/rows docs/research/runs/council/bold || fail "the programs here aren't those of $COMMIT"
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/storms_real.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="STORMS ON THE REAL FILE, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
O='read=never-all-in+near-all-in&map=1'       # as in every strike before this one (../safer), so that the rows stand beside those on the same cards: without the mend and without `tiny-first`
if [ -z "${PRACTICE:-}" ]; then
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) &&
    SECOND_CARDS=$(for d in ~/abstraction/k200-second ~/braver-exam/cards/k200-second ~/thinker-exam/cards/k200-second ~/told-alone/cards/k200-second ~/real-cheat/cards/k200-second; do
      [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 ] && { echo "$d"; break; }; done; true)
  [ -n "${SECOND_CARDS:-}" ] || { SECOND=; say "WITHOUT second: the blocks beside strangers are left out"; }
  (cd engine && cargo build -q --release -p council --example warm --example strike --example lone) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release; NOTES=1320361 CARDS=1320363 FIRST=1320368 STRIKES=1320369 DEALS=300 EACH=4 SESSIONS=8 EVENINGS=24
else
  : "${BIN:=$PWD/engine/target/release}"; NOTES=1320735 CARDS=1320735 FIRST=1320735 STRIKES=1320735 DEALS=${DEALS:-6} EACH=1 SESSIONS=1 EVENINGS=${EVENINGS:-6}
fi
X=$BIN/examples; F="$FIVE?tables=$FIVE_CARDS&$O"; HIS="${SECOND:+$SECOND?tables=${SECOND_CARDS:-}&$O}"; mkdir -p "$OUT"/{notes,strikes,lone,check}
python3 $J/shares.py usual "$W/usual" > "$W/usual.txt" 2>&1 || stop "the rows of before can't be read"
words() { case $1 in today) echo 'salt=1&home=seat&pays=0.06&credit=900';; fitted) echo 'salt=1&home=seat&pays=0.06&credit=900&agree=off&bluffs=agree&pull=1:1:0.03';;
  trim) echo 'salt=1&home=seat&pays=0.06&credit=900&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03';; esac; }        # the ways of A (fitted) and B (trim), ../../bold/prices/ways.txt and ../safer/ways.txt
notes() { # WAY: somebody acts as `storms:100` for 100 hands before five councils. What they then know about him; the strikes need it
  local n=$OUT/notes/storms100-$1-late; [ ! -s "$n.slots" ] || [ ! -s "$W/$1.txt" ] || return 0
  "$X/warm" --file "$F" --council "$(words $1)" --weak storms:100 --tables 1316671 --seed $NOTES --sessions $EVENINGS --hands 100 --write $EVENINGS --odds "$n.odds" --threads 4 --out "$W/$1.part" > "$n.log" 2>&1 < /dev/null &&
    mv "$W/$1.part" "$W/$1.txt" && python3 docs/research/runs/council/bold/prices/read.py late "$n.odds" 16 > "$n.slots" && say "notes $1: $(wc -l < "$n.slots") sessions opened"; }
struck() { # WAY COUNCILS FIRST NAME [MORE...]
  local way=$1 many=$2 k=$3 to=$4; shift 4
  if [ $way = plain ]; then "$X/strike" --file "$F" --council plain --councils $many --settings trap-all,trap6 --seed $CARDS --deals $DEALS --first $k --count $EACH --books 1 --threads 4 --to "$to" "$@"; return; fi
  local n=$way; [ $way != trim ] || n=fitted; notes $n || return 1
  local open; open=$(wc -l < "$OUT/notes/storms100-$n-late.slots"); [ "$open" -gt "$k" ] || { echo "only $open sessions opened"; return 0; }
  "$X/strike" --file "$F" --council "$(words $way)" --councils $many --settings trap-all,trap6 --seed $CARDS --deals $DEALS --first $k --count $((open - k < EACH ? open - k : EACH)) --books 1 --threads 4 \
    --notes "$W/$n.txt" --slots "$OUT/notes/storms100-$n-late.slots" --to "$to" "$@"; }
alone() { # WAY KIND SESSION OUT HOW SETTINGS [MORE...]
  local way=$1 kind=$2 s=$3 to=$4 how=$5 who=$6; shift 6
  "$X/lone" --file "$F" --council "$(words $way)" --kind $kind --tables 1316671 --seed $FIRST --strikes $STRIKES --how $how --settings $who --deals $DEALS --sessions $SESSIONS --first $s --books 1 --threads 4 \
    --odds "$to.sure" --every "$to.odds" --out "$to.part.csv" "$@" && mv "$to.part.books" "$to.books" && mv "$to.part.csv" "$to.csv"; }
play() { # one block
  local what a b c; IFS=: read -r what a b c <<< "$1"
  case $what in
  check) EACH=1 struck plain 5 0 "$OUT/check/plain" && SESSIONS=1 alone today formula 0 "$OUT/check/today-formula" limps:1 trap-all;;
  five) struck $a 5 $b "$OUT/strikes/storms100-late.$a";;
  two) struck $a 2 $b "$OUT/strikes/storms100-late.${a}two";;
  strangers) [ -n "$HIS" ] || { echo "second isn't here"; return 1; }; struck $a 2 $b "$OUT/strikes/storms100-late.${a}strangers" --beside "$HIS";;
  alone) local more=(--plain "$W/usual/$b.csv"); [ -z "${PRACTICE:-}" ] || more=(); alone $a $b $c "$OUT/lone/$a-$b-$c" storms:100 trap-all,trap6 "${more[@]}";;
  esac; }
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
i=0 have=0 wrong=; say "it plays"
for x in ${ONLY:-}; do rm -f "$OUT/done-${x//:/-}"; done        # strikes that are there stay
while read -r name minutes; do
  i=$((i + 1)); done=$OUT/done-${name//:/-}; [ ! -e "$done" ] || { have=$((have + 1)); continue; }
  [ $((($(date +%s) - from) / 60)) -lt "${MINUTES:-80}" ] || { say "no time for $name"; continue; }
  at=$(date +%s)
  for again in 1 2; do play "$name" >> "$W/said-${name//:/-}.txt" 2>&1 < /dev/null && touch "$done" && break; done
  if [ -e "$done" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $name: $(($(date +%s) - at)) s of $((minutes * 60))" >> "$W/steps.txt"; else wrong="$name: $(tail -c 150 "$W/said-${name//:/-}.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
done < <(if [ -n "${ONLY:-}" ]; then for x in $ONLY; do echo "$x 10"; done; else python3 $J/shares.py "$M" "$N"; fi)
cp "$W/steps.txt" "$OUT/steps.txt"
say "its time is over: $have blocks of $i"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
