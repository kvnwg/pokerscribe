#!/bin/bash
# README.md here, step 3: what three cheats take from B and from the told form `trim-rise-0.04-told` more with the word `draws=real`, on the real files. One of N free machines (4 cores, 15 GB of memory), $0. Not before step 2 says that the word is worth taking,
# or before the manager says so.
#   COMMIT=... MACHINE=3/5 BRANCH=claude/my-own bash docs/research/runs/council/draws/cheat.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/draws/cheat.sh look                                             what it is doing
# Made after ../alone/told_cheat/cheat.sh: the same cheats, tables and accounts, with B and B with the word as the two forms, and both rounds in one block (after about 10 hands of the mask, and after 60).
# It builds `lone`, checks the files and the card groups against their sha256, plays its share until MINUTES (120) are over, and pushes the rows UNREAD to BRANCH every 15 minutes. It needs `five`, `second`, and `small` for its tables.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, SMALL, SMALL_CARDS, SECOND, SECOND_CARDS (any files), BIN, REMOTE, DEALS, EACH, BLOCKS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/draws; ROWS=$J/cheat-rows
export W="${W:-$HOME/draws-cheat}" OUT="${W:-$HOME/draws-cheat}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "cheat.sh run"; }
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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$W/cards/$name" "$HOME/told-alone/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/cheat.sh || fail "the programs here aren't those of $COMMIT"
  pack=$ROWS/machine-$M-of-$N.tar.xz      # with a newer COMMIT the rows of before are only in the branch's history
  [ -e $pack ] || { mkdir -p $ROWS; git show "FETCH_HEAD:$pack" > "$W/before" 2>/dev/null && cp "$W/before" $pack; }
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  ! ls "$OUT"/*.done > /dev/null 2>&1 || [ "$(cat "$OUT/settings" 2>/dev/null)" = "$MACHINE" ] || fail "this machine has rows of another share: $(cat "$OUT/settings" 2>/dev/null). Another W= for these"
  echo "$MACHINE" > "$OUT/settings"
  setsid nohup bash $J/cheat.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="A CHEAT AND THE FALSE DRAWS, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
O=never-all-in+near-all-in
if [ -z "${PRACTICE:-}" ]; then
  unset DEALS EACH BLOCKS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) || stop "second is missing: the clever cheat plays it"
  SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || stop "the cards of second are missing"
  SMALL=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/small/strategy.bps ~/bots/stranger/*.bps ~/bots/small/*.bps) &&
    SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || { SMALL=; say "WITHOUT small: his tables are left out"; }
  (cd engine && cargo build -q --release -p council --example lone) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
F="$FIVE?tables=$FIVE_CARDS&read=$O&map=1"      # as in every strike so far, without the mend for very big raises
HIS="$SECOND?tables=$SECOND_CARDS&read=$O&map=1"; declare -A TABLE=([second]=$HIS [small]="${SMALL:+$SMALL?tables=$SMALL_CARDS&read=$O&map=1}")
# B's moves with an account that always covers a hand: what a hand is worth, not how many he gets. The steeper line of the told form (rise=0.04) changes no move, and the gate is open to him no longer (../alone/told_cheat/README.md, "The count for the steeper line").
B='salt=1&home=seat&pays=0.06&credit=900&agree=off&pull=1:1:0.03&rise=0.02&bluffs=off&sizes=agree'
seeds=(1321483 1321484) weak=(1321481 1321482); [ -z "${PRACTICE:-}" ] || seeds=(1321498 1321498) weak=(1321498 1321498); EACH=${EACH:-2} DEALS=${DEALS:-300}
lone() { "$BIN/examples/lone" --file "$F" --deals $DEALS --threads "${T:-4}" --sessions $EACH --council "$B;$B&draws=real" --names trim,word "$@" < /dev/null; }

# One block: EACH sessions at one table, all cheats on the same deals. p: he has our file and limps until the gate opens; w: the same, but he acts wild; c: the clever one, whose file is `second` (--his);
# l and n: p and c once more, after 60 hands of the mask. The plain file's hands are dealt once for p, w and l, and once for c and n. The clever one costs three times as much as the others, so he strikes in every other round only.
block() { # TABLE FIRST CLEVER(0 or 1)
  local f=$OUT/x-$1-$(printf %04d $2) s=trap-all; local -a at
  case $1 in small|second) local x=${TABLE[$1]}; at=(--strangers "$x;$x;$x;$x" --seed ${seeds[0]} --strikes ${seeds[1]});; *) at=(--kind $1 --tables 1316671 --seed ${weak[0]} --strikes ${weak[1]});; esac
  at+=(--first $2 --settings $s)
  lone "${at[@]}" --every "$f-p-WAY.every" --odds "$f-p-WAY.odds" --out "$f-p-WAY.csv" &&
  lone "${at[@]}" --plain "$f-p-trim.csv" --after 60 --odds "$f-l-WAY.odds" --out "$f-l-WAY.csv" &&
  lone "${at[@]}" --how storms:100 --plain "$f-p-trim.csv" --every "$f-w-WAY.every" --odds "$f-w-WAY.odds" --out "$f-w-WAY.csv" && { [ $3 = 1 ] || return 0; } &&
  lone "${at[@]}" --his "$HIS" --every "$f-c-WAY.every" --odds "$f-c-WAY.odds" --out "$f-c-WAY.csv" &&
  lone "${at[@]}" --his "$HIS" --plain "$f-c-trim.csv" --after 60 --odds "$f-n-WAY.odds" --out "$f-n-WAY.csv"; }

(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
kinds=(formula amateur learned); have=0 longest=0 wrong=; say "it plays"
# A round: small, second, small, second, one weak kind. Each machine every Nth block, and one further each round. The clock, never a figure, says where the list ends.
for ((i = 0; i < ${BLOCKS:-1000}; i++)); do
  [ $(((i + i / 5) % N + 1)) = "$M" ] || continue; r=$((i / 5))
  case $((i % 5)) in 0|2) his=small first=$((EACH * (2 * r + i % 5 / 2)));; 1|3) his=second first=$((1000 + EACH * (2 * r + i % 5 / 2)));; 4) his=${kinds[r % 3]} first=$((150000 + EACH * r));; esac
  [ $his != small ] || [ -n "$SMALL" ] || continue; f=$OUT/x-$his-$(printf %04d $first); [ ! -s "$f.done" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $(((at - from + longest) / 60)) -lt "${MINUTES:-120}" ] || break
  for again in 1 2; do block $his $first $(((r + 1) % 2)) > "$f.txt" 2>&1 && date -u +%FT%TZ > "$f.done" && break; done
  if [ -s "$f.done" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done
say "its time is over: $have blocks"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
