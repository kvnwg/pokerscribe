#!/bin/bash
# SITS_ALONE.md, part 5: the council told that it sits alone, on the real file `five` with its mend. One of N free machines (4 cores, 15 GB of memory), $0, an hour at most.
#   COMMIT=... MACHINE=3/6 BRANCH=claude/my-own bash docs/research/runs/council/alone/told_real.sh      starts it detached and comes back at once. The same line goes on after any stop
#   bash docs/research/runs/council/alone/told_real.sh look                                              what it is doing
# It builds `room`, checks the files and the card groups against their sha256, plays its share until MINUTES (50) are over, and pushes the rows UNREAD to BRANCH every 15 minutes.
# FORMS="today trim-rise-0.02 today-told trim-rise-0.03-told": other forms, by their names in forms.txt; the same for all machines. Without it A and B, untold and told.
# TABLES="0": only the tables of five strong ones ("2 3": only the mixed ones). Without it all.
# STRANGERS="small second": the strong players, a table each, and in turn beside the weak ones; `bot` is the outside bot. FORMS and GUESSES are the same for all machines, but STRANGERS may
#   differ by group, for files that not everybody has: MACHINE counts within the group (1/2 and 2/2 with STRANGERS="bot", 1/5 to 5/5 with "small second"). No stranger in two groups.
# GUESSES="big-tree second NAME=FILE@CARDS@SHA256[@RULES]": the files that the forms with the third answer (`trim-third`) carry as guesses at a strong stranger who isn't one of us
#   (../strong_stranger/README.md). Or a list for each table: GUESSES="small:big-tree,second second:big-tree,small bot:big-tree,second"; a machine needs only the files of its own tables.
#   At a stranger's own table his file is left out. small, second, big-tree and bot are known by name; any other says where it lies, its card groups
#   (k200, k10, k200-second, or FOLDER#SHA256 of its river.abs) and its sha256.
# BESIDE= (empty): today's bot needn't sit there. FROM_ROUND=40: later rounds, so cards that no share has played. Both the same for all machines, and again whenever the line goes on after a stop.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS, PATCH, SMALL, SMALL_CARDS, SECOND, SECOND_CARDS (any files), BIN, REMOTE, SESSIONS, HANDS, ROUNDS.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/alone; ROWS=$J/told-rows
export W="${W:-$HOME/told-alone}" OUT="${W:-$HOME/told-alone}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "told_real.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/6"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH


# The forms by their names in forms.txt. Told ones are read against today's as it is, today's told and themselves untold, so those have to sit there too.
FORMS=${FORMS:-today lent-rise-0.02 trim-rise-0.02 today-told lent-rise-0.02-told trim-rise-0.02-told}
TABLES=${TABLES:-2 3 0}; STRANGERS=${STRANGERS:-small second}; GUESSES=${GUESSES:-}
guesses_at() { [[ "$GUESSES" == *:* ]] || { echo "$GUESSES"; return; }; local x; for x in $GUESSES; do [ "${x%%:*}" != "$1" ] || tr , ' ' <<< "${x#*:}"; done; }      # the list for this stranger's table
form() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' $J/forms.txt; }
wrong_words() { # says what is wrong with the settings, or nothing
  local n x with
  [[ "$TABLES" =~ ^[023]( [023])*$ ]] || { echo 'TABLES="2 3 0"'; return; }
  for n in $FORMS ${BESIDE-today today-told}; do
    [ -n "$(form "$n")" ] || { echo "no form $n in forms.txt"; return; }
    [[ " $FORMS " == *" $n "* ]] || { echo "$n has to be among the forms"; return; }
    case $n in today*) continue;; *-rise-*-told) with=${n%%-*}-rise-0.02;; *-told) with=${n%-told};; *) continue;; esac
    [[ " $FORMS " == *" $with "* ]] || { echo "$n needs $with beside it"; return; }
  done
  for n in $STRANGERS; do case $n in small|second|bot);; *) echo "no stranger $n: small, second or bot"; return;; esac; done
  local one='(small|second|big-tree|bot|[a-z0-9-]+=[^@,:]+@[^@,:]+@[0-9a-f]{64}(@[^@,:]+)?)'
  for x in $GUESSES; do
    if [[ "$GUESSES" == *:* ]]; then [[ "$x" =~ ^(small|second|bot):$one(,$one)*$ ]] || { echo "guesses $x: TABLE:NAME,NAME"; return; }
    else [[ "$x" =~ ^$one$ ]] || { echo "guess $x: small, second, big-tree, bot or NAME=FILE@CARDS@SHA256[@RULES]"; return; }; fi; done
  [[ "$FORMS" != *third* ]] && { [ -z "$GUESSES" ] || echo "GUESSES are for the forms with the third answer, and there is none"; return; }
  for n in $STRANGERS; do with=0; for x in $(guesses_at "$n"); do [ "${x%%=*}" = "$n" ] || with=1; done; [ $with = 1 ] || { echo "no guess is left at the table of $n: his own file is never one"; return; }; done
}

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
  join; git diff --quiet "$COMMIT" HEAD -- engine $J/told_real.sh $J/forms.txt || fail "the programs here aren't those of $COMMIT"
  [ ! -e $ROWS/machine-$M-of-$N.tar.xz ] || tar -xJf $ROWS/machine-$M-of-$N.tar.xz -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  said=$(wrong_words); [ -z "$said" ] || fail "$said"
  said="FORMS=$(echo $FORMS)
STRANGERS=$(echo $STRANGERS)
GUESSES=$(echo $GUESSES)"
  ! ls "$OUT"/*.csv > /dev/null 2>&1 || [ ! -s "$OUT/settings" ] || [ "$(cat "$OUT/settings")" = "$said" ] || fail "this machine has rows of other settings: $(paste -sd' ' "$OUT/settings"). Another W= for these"
  echo "$said" > "$OUT/settings"; echo "$TABLES" > "$W/tables"
  setsid nohup bash $J/told_real.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; from=$(date +%s); NAME="TOLD ALONE, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
set_to() { sed -n "s/^$1=//p" "$OUT/settings"; }; FORMS=$(set_to FORMS) STRANGERS=$(set_to STRANGERS) GUESSES=$(set_to GUESSES) TABLES=$(cat "$W/tables")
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
  unset SESSIONS HANDS ROUNDS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(groups k200) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p council --example room) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
F="$FIVE?tables=$FIVE_CARDS&read=$O+tiny-first&map=1&patch=$PATCH?from=1.6"
# A guess that is missing would make another bot of the forms that carry it, so then nothing plays. A stranger who is missing only leaves out his own tables.
declare -A GUESS HIS ARMS
for his in $STRANGERS; do for x in $(guesses_at "$his"); do n=${x%%=*}; [ "$n" = "$his" ] || [ -n "${GUESS[$n]:-}" ] || GUESS[$n]=$(file_of "$x") || stop "the guess $n is missing, or it is another form of it"; done; done
for his in $STRANGERS; do
  at=$(file_of "$his") || { say "WITHOUT $his: his tables are left out"; HIS[$his]=; continue; }
  IFS=@ read -r file folder rules <<< "$at"; HIS[$his]="$file?tables=$folder${rules:+&read=$rules}&map=1"
  guesses=; for x in $(guesses_at "$his"); do n=${x%%=*}; [ "$n" = "$his" ] || [ "${GUESS[$n]%%@*}" = "$file" ] || cmp -s "${GUESS[$n]%%@*}" "$file" || guesses="$guesses&stranger=${GUESS[$n]}"; done      # never his own file, under another name either
  [[ "$FORMS" != *third* ]] || [ -n "$guesses" ] || stop "no guess is left at the table of $his"
  all=; for n in $FORMS; do all=$all,$(form "$n"); done; all=${all#,}; ARMS[$his]=${all//&stranger=GUESSES/"$guesses"}
done
[ -n "$(printf %s "${HIS[@]}")" ] || stop "none of the strangers is here"

# The blocks, 16 sessions each (every start of the program costs half a minute), in one list for all machines: WEAK:KIND:PEOPLE:CARDS:FIRST:STRANGER. A round is two and three weak of five at every kind, and two blocks of five strong ones for
# each stranger. Beside the weak ones the strangers hold the strong chairs in turn, a round each. The clock, never a figure, says where the list ends.
blocks() {
  local r k kind people cards first at x=${SESSIONS:-16}; local -a who; read -ra who <<< "$STRANGERS"
  for ((r = ${FROM_ROUND:-0}; r < ${ROUNDS:-200}; r++)); do
    for k in 0 1 2 3 4; do
      kind=$(cut -d ' ' -f $((k + 1)) <<< "folk formula amateur learned gut"); people=1316671 first=$((130000 + x * r)) cards=$((1320579 + k)); [ $kind != folk ] || { people=1317859; first=$((110000 + x * r)); }
      [ "${who[r % ${#who[@]}]}" != bot ] || first=$((first + 5000))       # the bot's machines are a group of their own, with a list of their own: never the others' sessions
      [ -z "${PRACTICE:-}" ] || { cards=1320638; first=$((first + 60000)); }
      for at in 2 3; do [[ " $TABLES " != *" $at "* ]] || echo "$at:$kind:$people:$cards:$first:${who[r % ${#who[@]}]}"; done
    done
    [[ " $TABLES " == *" 0 "* ]] || continue
    for k in 0 1; do for at in "${who[@]}"; do case $at in small) cards=1320584;; second) cards=1320585;; bot) cards=1320586;; esac; [ -z "${PRACTICE:-}" ] || cards=1320638; echo "0:folk:1317859:$cards:$((x * (2 * r + k))):$at"; done; done
  done
}
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
i=0 have=0 longest=0 wrong=; say "it plays"
while IFS=: read -r weak kind people cards first his; do
  mine=$(((i + i / 14) % N + 1)); i=$((i + 1)); [ $mine = "$M" ] && [ -n "${HIS[$his]}" ] || continue        # shifted by one each round, so that no table hangs on one machine
  f=$OUT/r$weak-told-$kind-$first-$his; [ ! -s "$f.csv" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $(((at - from + longest) / 60)) -lt "${MINUTES:-50}" ] || break
  for again in 1 2; do
    "$BIN/examples/room" --file "$F" --strong "${HIS[$his]}" --weak $weak --table $kind --tables $people --seed $cards --first $first --sessions ${SESSIONS:-16} --hands ${HANDS:-300} --price 60 --threads 4 \
      --arms "${ARMS[$his]}" --out "$f.part" --moves "$f.moves.csv" > "$f.txt" 2>&1 < /dev/null && mv "$f.part" "$f.csv" && break
  done
  if [ -s "$f.csv" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f"): $(head -1 "$f.txt")" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; rm -f "$f.moves.csv"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done < <(blocks)
say "its time is over: $have blocks of $i"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: ALL ITS ROWS ARE THERE, $have blocks$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
