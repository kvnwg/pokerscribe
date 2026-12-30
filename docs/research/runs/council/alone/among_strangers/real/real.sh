#!/bin/bash
# What a perfect cheat wins beside four real strong strangers (README.md here): from our plain file, and from open councils of today's, A and B. One of N free machines (4 cores, 15 GB of memory), $0, an hour at most.
#   COMMIT=... MACHINE=3/6 BRANCH=claude/my-own bash docs/research/runs/council/alone/among_strangers/real/real.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/among_strangers/real/real.sh look                                              what it is doing
# It builds `lone`, checks the files and the card groups against their sha256, plays its share until MINUTES (45) are over, and pushes the rows UNREAD to BRANCH every 15 minutes.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, SMALL, SMALL_CARDS, SECOND, SECOND_CARDS (any files), BIN, REMOTE, DEALS, MORE, EACH, BLOCKS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone/among_strangers/real; ROWS=$J/rows
export W="${W:-$HOME/among-real}" OUT="${W:-$HOME/among-real}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "real/real.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/6"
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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/real.sh || fail "the programs here aren't those of $COMMIT"
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/real.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="AMONG REAL STRANGERS, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  unset DEALS MORE EACH BLOCKS SMALL SECOND
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  SMALL=$(place "small" ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) &&
    SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || { SMALL=; say "WITHOUT small: its blocks are left out"; }
  SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) &&
    SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || { SECOND=; say "WITHOUT second: its blocks are left out"; }
  [ -n "$SMALL$SECOND" ] || stop "neither of the two strangers is here"
  (cd engine && cargo build -q --release -p council --example lone) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
O="read=never-all-in+near-all-in&map=1"; F="$FIVE?tables=$FIVE_CARDS&$O"      # as in every strike so far, without the mend for very big raises
declare -A HIS=([a]="${SMALL:+$SMALL?tables=${SMALL_CARDS:-}&$O}" [b]="${SECOND:+$SECOND?tables=${SECOND_CARDS:-}&$O}")      # a: small, b: second
# The three ways to the letter as in ../run.sh, with an account that always covers a hand: what a hand is worth, not how many he gets.
ACCOUNT='salt=1&home=seat&pays=0.06&credit=900'; FIT='&agree=off&pull=1:1:0.03&rise=0.02'; WAYS="$ACCOUNT;$ACCOUNT$FIT&bluffs=agree;$ACCOUNT$FIT&bluffs=off&sizes=agree"
seeds=(1320806 1320807); [ -z "${PRACTICE:-}" ] || seeds=(1320836 1320837); EACH=${EACH:-1}

(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
have=0 longest=0 wrong=; say "it plays"
# Blocks of EACH sessions, dealt out to the machines in turn; each machine changes strangers from block to block. The clock, never a figure, says where the list ends.
for ((j = 0; j < ${BLOCKS:-100}; j++)); do
  his=$([ $(((j + M) % 2)) = 0 ] && echo a || echo b); [ -n "${HIS[$his]}" ] || continue
  first=$((EACH * (j * N + M - 1))); x=${HIS[$his]}; f=$OUT/strikes-$his-$(printf %04d $first); [ ! -s "$f.done" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $(((at - from + longest) / 60)) -lt "${MINUTES:-45}" ] || break
  for again in 1 2; do
    "$BIN/examples/lone" --file "$F" --strangers "$x;$x;$x;$x" --council "$WAYS" --names today,fitted,trim --seed ${seeds[0]} --strikes ${seeds[1]} --settings trap6,trap-all,fcpa6 --deals ${DEALS:-300} --more ${MORE:-900} \
      --books 1 --first $first --sessions $EACH --threads 4 --out "$f-WAY.csv" > "$f.txt" 2>&1 < /dev/null && [ -s "$f-more.csv" ] && date -u +%FT%TZ > "$f.done" && break
  done
  if [ -s "$f.done" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; rm -f "$f"-*; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done
say "its time is over: $have blocks"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
