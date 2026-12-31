#!/bin/bash
# README.md here: what three cheats take from the council that is told that it sits alone, among strong strangers, on the real files. One of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=3/5 STRANGERS="small second" BRANCH=claude/my-own bash docs/research/runs/council/alone/told_cheat/cheat.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/told_cheat/cheat.sh look                                                                    what it is doing
# It builds `lone`, checks the files and the card groups against their sha256, plays its share until MINUTES (70) are over, and pushes the rows UNREAD to BRANCH every 15 minutes.
# STRANGERS: the strong players at the table, a block each in turn: "small second", or "bot" (the outside bot). Machines with the bot are a group of their own: MACHINE counts within the group.
# LATE=60 before the same line, on the same machine or its branch, once its rows are there: the second round. On the blocks that it has, told B alone is struck once more, after 60 hands of the mask in place of about 10.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, SMALL, SMALL_CARDS, SECOND, SECOND_CARDS, BIG, BIG_CARDS, BOT, BOT_CARDS (any files), BIN, REMOTE, DEALS, EACH, BLOCKS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone/told_cheat; ROWS=$J/rows
export W="${W:-$HOME/told-cheat}" OUT="${W:-$HOME/told-cheat}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "cheat.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/6"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
[[ "${LATE:-60}" =~ ^[0-9]+$ ]] && [ "${LATE:-60}" -ge 20 ] && [ "${LATE:-60}" -le 100 ] || fail "LATE=60, from 20 to 100"
export COMMIT MACHINE BRANCH LATE="${LATE:-}"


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
  for d in "$HOME/abstraction/$name" "$HOME/braver-exam/cards/$name" "$HOME/thinker-exam/cards/$name" "$W/cards/$name" "$HOME/told-alone/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

STRANGERS=${STRANGERS:-small second}
if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  for n in $STRANGERS; do case $n in small|second|bot);; *) fail "no stranger $n: small, second or bot";; esac; done
  [ -z "$(git ls-files $ROWS)" ] || git checkout -q HEAD -- $ROWS      # a pack that a stop left uncommitted: it is made anew from $W
  rm -f "$W/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/cheat.sh || fail "the programs here aren't those of $COMMIT"
  pack=$ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz      # with a newer COMMIT the rows of before are only in the branch's history
  [ -e $pack ] || { mkdir -p $ROWS; git show "FETCH_HEAD:$pack" > "$W/before" 2>/dev/null && cp "$W/before" $pack; }
  [ ! -e $ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N-${STRANGERS// /-}.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  ! ls "$OUT"/*.done > /dev/null 2>&1 || [ "$(cat "$OUT/settings" 2>/dev/null)" = "$MACHINE $STRANGERS" ] || fail "this machine has rows of another share: $(cat "$OUT/settings" 2>/dev/null). Another W= for these"
  [ -z "$LATE" ] || ls "$OUT"/x-*.done > /dev/null 2>&1 || fail "LATE is the second round, and no block of the first one is here or on $BRANCH"
  echo "$MACHINE $STRANGERS" > "$OUT/settings"
  setsid nohup bash $J/cheat.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="A CHEAT AND THE TOLD FORM, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N ($STRANGERS)${LATE:+, AFTER $LATE HANDS}"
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
  bot) f=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp) && [ -d "${f%/*}/buckets-200" ] && echo "plcp:$f@${f%/*}/buckets-200";;
  *) IFS=@ read -r f t sha rules <<< "${1#*=}"; f=$(place "${1%%=*}" "$sha" "${f/#\~/$HOME}") && t=$(groups "$t") && echo "$f@$t@${rules:-$O}";; esac; }
if [ -z "${PRACTICE:-}" ]; then
  unset DEALS EACH BLOCKS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  FIVE_CARDS=$(groups k200) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p council --example lone) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
F="$FIVE?tables=$FIVE_CARDS&read=$O&map=1"      # as in every strike so far, without the mend for very big raises
# FILE@FOLDER[@RULES] for the third answer, and the same as a player at the table. big-tree and second are carried by everybody, so without them nothing plays; small is, at the table of second.
declare -A AT TABLE CARRY OWN
for n in second big-tree; do AT[$n]=$(file_of $n) || stop "$n is missing, or it is another form of it"; done
for n in small bot; do [[ " $STRANGERS " != *" $n "* ]] || AT[$n]=$(file_of $n) || stop "$n is missing, or it is another form of it"; done
[[ " $STRANGERS " != *" second "* ]] || [ -n "${AT[small]:-}" ] || AT[small]=$(file_of small) || stop "small is missing, and the third answer carries it at the table of second"
seat() { local file folder rules; IFS=@ read -r file folder rules <<< "${AT[$1]}"; echo "$file?tables=$folder${rules:+&read=$rules}&map=1"; }
carry() { local n; for n in "$@"; do printf '&stranger=%s' "${AT[$n]}"; done; }
for n in $STRANGERS; do TABLE[$n]=$(seat $n); done
# Whom the third answer carries at whose table: never the file of anybody who sits there. OWN: where the clever cheat, whose own file is `second`, sits there too.
CARRY=([small]=$(carry big-tree second) [second]=$( [ -z "${AT[small]:-}" ] || carry big-tree small) [bot]=$(carry big-tree second))
OWN=([small]=$(carry big-tree) [second]=${CARRY[second]} [bot]=$(carry big-tree))
# The ways to the letter as in ../among_strangers/run.sh, with an account that always covers a hand: what a hand is worth, not how many he gets. trim is B, third is B with the third answer.
ACCOUNT='salt=1&home=seat&pays=0.06&credit=900'; B="$ACCOUNT&agree=off&pull=1:1:0.03&rise=0.02&bluffs=off&sizes=agree"
seeds=(1320587 1320588) weak=(1320589 1320590); [ -z "${PRACTICE:-}" ] || seeds=(1320639 1320640) weak=(1320639 1320640); EACH=${EACH:-3} DEALS=${DEALS:-300}
lone() { "$BIN/examples/lone" --file "$F" --deals $DEALS --threads 4 "$@" < /dev/null; }      # all else after it

# One block: EACH sessions beside four of HIS, all three cheats on the same deals. p: he has our file and limps until the gate opens; w: the same, but he acts wild (storms:100), p's rows of the plain file
# serve him too; c: the clever one, whose file is `second` (--his). In every third block a second attacker, trap6, so that it is known who is the best one.
block() { # HIS FIRST NAME ATTACKERS
  local x=${TABLE[$1]} f=$OUT/x-$1-$(printf %04d $2) ways="$ACCOUNT;$B;$B${CARRY[$1]}" own="$ACCOUNT;$B;$B${OWN[$1]}" names=today,trim,third mask=
  [ "$1" = second ] || { own="$own;$B${CARRY[$1]}"; mask=,mask; }       # mask: the clever one's own file is among the carried ones
  local -a same=(--strangers "$x;$x;$x;$x" --seed ${seeds[0]} --strikes ${seeds[1]} --first $2 --sessions $EACH)
  lone "${same[@]}" --council "$ways" --names $names --settings $3 --every "$f-p-WAY.every" --odds "$f-p-WAY.odds" --out "$f-p-WAY.csv" &&
  lone "${same[@]}" --council "$ways" --names $names --settings trap-all --how storms:100 --plain "$f-p-today.csv" --every "$f-w-WAY.every" --odds "$f-w-WAY.odds" --out "$f-w-WAY.csv" &&
  lone "${same[@]}" --council "$own" --names $names$mask --settings $3 --his "$(seat second)" --every "$f-c-WAY.every" --odds "$f-c-WAY.odds" --out "$f-c-WAY.csv"; }
# The second round, on a block that is there: l: the perfect cheat after LATE hands, n: the clever one. The same sessions and deals; the plain file's hands are those of the first round.
late() { # HIS FIRST
  local x=${TABLE[$1]} f=$OUT/x-$1-$2; local -a same=(--strangers "$x;$x;$x;$x" --seed ${seeds[0]} --strikes ${seeds[1]} --first $((10#$2)) --sessions $EACH --council "$B" --names trim --settings trap-all --after $LATE)
  lone "${same[@]}" --plain "$f-p-today.csv" --odds "$f-l-WAY.odds" --out "$f-l-WAY.csv" &&
  lone "${same[@]}" --his "$(seat second)" --plain "$f-c-today.csv" --odds "$f-n-WAY.odds" --out "$f-n-WAY.csv"; }
# The check beside weak players: B and B with the third answer, one session of one kind, after limping and after the storms.
check() { # KIND FIRST
  local f=$OUT/k-$1-$(printf %04d $2); local -a same=(--kind $1 --tables 1316671 --seed ${weak[0]} --strikes ${weak[1]} --first $2 --sessions 1 --settings trap-all --council "$B;$B$(carry big-tree second)" --names trim,third)
  lone "${same[@]}" --every "$f-p-WAY.every" --odds "$f-p-WAY.odds" --out "$f-p-WAY.csv" &&
  lone "${same[@]}" --how storms:100 --plain "$f-p-trim.csv" --every "$f-w-WAY.every" --odds "$f-w-WAY.odds" --out "$f-w-WAY.csv"; }

(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
read -ra who <<< "$STRANGERS"; kinds=(formula amateur learned)
have=0 longest=0 wrong=; say "it plays${LATE:+ the second round}"
# Every stranger has sessions of his own, and every machine every Nth block; it changes strangers from block to block. The clock, never a figure, says where the list ends. Block 1 is the check.
there=(); [ -z "$LATE" ] || for d in "$OUT"/x-*.done; do case $d in *-late.done|*'*'*);; *) d=$(basename "$d" .done); there+=("${d#x-}");; esac; done
for ((r = -1; r < ${BLOCKS:-100}; r++)); do
  if [ -n "$LATE" ]; then [ $((r + 1)) -lt ${#there[@]} ] || break; d=${there[r + 1]}; todo=(late ${d%-*} ${d##*-}); f=$OUT/x-$d-late
  elif [ $r = -1 ]; then g=$((M - 1)); [ "$STRANGERS" != bot ] || g=$((M + 4)); todo=(check ${kinds[g % 3]} $((150000 + g))); f=$OUT/k-${todo[1]}-$(printf %04d ${todo[2]})
  else his=${who[(M + r) % ${#who[@]}]}; case $his in small) at=0;; second) at=1000;; bot) at=2000;; esac
    first=$((at + EACH * (r * N + M - 1))); todo=(block $his $first $([ $((r % 3)) = 0 ] && echo trap-all,trap6 || echo trap-all)); f=$OUT/x-$his-$(printf %04d $first); fi
  [ ! -s "$f.done" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $(((at - from + longest) / 60)) -lt "${MINUTES:-70}" ] || break
  for again in 1 2; do "${todo[@]}" > "$f.txt" 2>&1 && date -u +%FT%TZ > "$f.done" && break; done
  if [ -s "$f.done" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done
say "its time is over: $have blocks"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
