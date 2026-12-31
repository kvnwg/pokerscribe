#!/bin/bash
# README.md here: what three cheats take in a hand from our council that plans ahead (ahead=12:2) and from the one that doesn't, on the real files. One of N free machines (4 cores), $0.
#   COMMIT=... MACHINE=3/5 STRANGERS="small second" BRANCH=claude/my-own bash docs/research/runs/council/rest/planning_cheat_real/strike.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/rest/planning_cheat_real/strike.sh look                                                                    what it is doing
# It builds `lone`, checks the files and the card groups against their sha256, plays its share until MINUTES (50) are over, and pushes the rows UNREAD to BRANCH every 15 minutes.
# STRANGERS: who else sits at the table, a block each in turn: "small second" or "bot" (the outside bot), four of the same strong one; or "formula amateur learned", four weak ones.
# Machines with the same list are a group of their own: MACHINE counts within the group.
# Made from ../fifth_cheat_real/strike.sh: the same strikes, all after 60 hands of the mask, two councils on the same deals. He has 100 of our 1,326 hands in mind (--sample), or a deal would take a minute, and the first council's notes go for both.
# The try: PRACTICE=1 with SAMPLE, FIVE, FIVE_CARDS, SMALL, SMALL_CARDS, SECOND, SECOND_CARDS, BOT, BOT_CARDS (any files), BIN, REMOTE, DEALS, EACH, BLOCKS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/rest/planning_cheat_real; ROWS=$J/rows
export W="${W:-$HOME/planning-cheat}" OUT="${W:-$HOME/planning-cheat}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "strike.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/6"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH; LATE=60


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
  mkdir -p $ROWS; f=$ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz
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
  for d in "$HOME/abstraction/$name" "$HOME"/*/cards/"$name" "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

STRANGERS=${STRANGERS:-small second}
if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  for n in $STRANGERS; do case $n in small|second|bot|formula|amateur|learned);; *) fail "nobody is called $n: small, second, bot, formula, amateur or learned";; esac; done
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/strike.sh || fail "the programs here aren't those of $COMMIT"
  pack=$ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz      # with a newer COMMIT the rows of before are only in the branch's history
  [ -e $pack ] || { mkdir -p $ROWS; git show "FETCH_HEAD:$pack" > "$W/before" 2>/dev/null && cp "$W/before" $pack; }
  [ ! -e $ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  ! ls "$OUT"/*.done > /dev/null 2>&1 || [ "$(cat "$OUT/settings" 2>/dev/null)" = "$MACHINE $STRANGERS" ] || fail "this machine has rows of another share: $(cat "$OUT/settings" 2>/dev/null). Another W= for these"
  echo "$MACHINE $STRANGERS" > "$OUT/settings"
  setsid nohup bash $J/strike.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="PLANNING AHEAD AND THE CHEAT ON THE REAL FILE, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N ($STRANGERS)"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
O=never-all-in+near-all-in
groups() { # CARDS: the folder with these card groups
  case $1 in
  k200) cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200;;
  k10) cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1;;
  k200-second) cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity;;
  *\#*) local d=${1%#*}; d=${d/#\~/$HOME}; place "the card groups in $d" "${1##*#}" "$d/river.abs" > /dev/null && echo "$d";;
  *) echo "no card groups $1" >&2; return 1;; esac; }
file_of() { # NAME or NAME=FILE@CARDS@SHA256[@RULES]: FILE@FOLDER[@RULES], checked to the byte. Of the try's files nothing is checked
  local f t sha rules
  if [ -n "${PRACTICE:-}" ]; then case $1 in
    small) echo "$SMALL@$SMALL_CARDS@$O";; second) echo "$SECOND@$SECOND_CARDS@$O";; big-tree) echo "$BIG@$BIG_CARDS@$O";; bot) echo "$BOT@$BOT_CARDS@$O";;
    *=*) IFS=@ read -r f t sha rules <<< "${1#*=}"; f=$(place "${1%%=*}" "$sha" "${f/#\~/$HOME}") && t=$(groups "$t") && echo "$f@$t@${rules:-$O}";; *) return 1;; esac; return; fi
  case $1 in
  small) f=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) && t=$(groups k10) && echo "$f@$t@$O";;
  second) f=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) && t=$(groups k200-second) && echo "$f@$t@$O";;
  big-tree) f=$(place "big-tree in its small form" 05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c ~/bots/big-tree/strategy.bps ~/bots/big-tree/*.bps) && t=$(groups k200) && echo "$f@$t@$O";;
  bot) f=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/told-exam/B/B-small.plcp ~/exam-four-rows/B/B-small.plcp) && [ -d "${f%/*}/buckets-200" ] && echo "plcp:$f@${f%/*}/buckets-200";;
  *) IFS=@ read -r f t sha rules <<< "${1#*=}"; f=$(place "${1%%=*}" "$sha" "${f/#\~/$HOME}") && t=$(groups "$t") && echo "$f@$t@${rules:-$O}";; esac; }
if [ -z "${PRACTICE:-}" ]; then
  unset DEALS EACH BLOCKS SAMPLE
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  FIVE_CARDS=$(groups k200) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p council --example lone) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
F="$FIVE?tables=$FIVE_CARDS&read=$O&map=1"      # as in every strike so far, without the mend for very big raises
declare -A AT TABLE
for n in second $STRANGERS; do case $n in formula|amateur|learned) continue;; esac; AT[$n]=$(file_of $n) || stop "$n is missing, or it is another form of it"; done      # second is the clever cheat's own file, too
seat() { local file folder rules; IFS=@ read -r file folder rules <<< "${AT[$1]}"; echo "$file?tables=$folder${rules:+&read=$rules}&map=1"; }
for n in $STRANGERS; do case $n in formula|amateur|learned);; *) TABLE[$n]=$(seat $n);; esac; done
# The ways of our best bot's council to the letter as in ../../alone/told_cheat/cheat.sh, with an account that always covers a hand: what a hand is worth, not how many he gets.
B='salt=1&home=seat&pays=0.06&credit=900&agree=off&pull=1:1:0.03&rise=0.02&bluffs=off&sizes=agree'
seeds=(1321841 1321842); [ -z "${PRACTICE:-}" ] || seeds=(1321859 1321860); EACH=${EACH:-1} DEALS=${DEALS:-16} SAMPLE=${SAMPLE:-100}
lone() { "$BIN/examples/lone" --file "$F" --deals $DEALS --threads 4 "$@" < /dev/null; }      # all else after it

# One block: EACH sessions beside four of HIS, all three cheats on the same deals, each after 60 hands of his mask. l: he has our file and limps; w: the same, but he acts wild (storms:100), the plain
# file's hands are those of l; n: the clever one, who limps and whose file is `second` (--his).
block() { # HIS FIRST
  local x=${TABLE[$1]:-} f=$OUT/x-$1-$(printf %04d $2); local -a table
  case $1 in formula|amateur|learned) table=(--kind $1 --tables 1316671);; *) table=(--strangers "$x;$x;$x;$x");; esac
  local -a same=("${table[@]}" --seed ${seeds[0]} --strikes ${seeds[1]} --first $2 --sessions $EACH --notes first --council "$B;$B&ahead=12:2" --names trim,ahead --settings trap-all --after $LATE --sample $SAMPLE)
  lone "${same[@]}" --odds "$f-l-WAY.odds" --out "$f-l-WAY.csv" &&
  lone "${same[@]}" --how storms:100 --plain "$f-l-trim.csv" --odds "$f-w-WAY.odds" --out "$f-w-WAY.csv" &&
  lone "${same[@]}" --his "$(seat second)" --odds "$f-n-WAY.odds" --out "$f-n-WAY.csv"; }

(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
read -ra who <<< "$STRANGERS"; have=0 longest=0 wrong=; say "it plays"
# Every stranger has sessions of his own, and every machine every Nth block; it changes strangers from block to block. The clock, never a figure, says where the list ends.
for ((r = 0; r < ${BLOCKS:-100}; r++)); do
  his=${who[(M + r) % ${#who[@]}]}; case $his in small) at=0;; second) at=1000;; bot) at=2000;; formula) at=193000;; amateur) at=194000;; learned) at=195000;; esac
  first=$((at + EACH * (r * N + M - 1))); todo=(block $his $first); f=$OUT/x-$his-$(printf %04d $first)
  [ ! -s "$f.done" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $(((at - from + longest) / 60)) -lt "${MINUTES:-50}" ] || break
  for again in 1 2; do "${todo[@]}" > "$f.txt" 2>&1 && date -u +%FT%TZ > "$f.done" && break; done
  if [ -s "$f.done" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done
say "its time is over: $have blocks"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
