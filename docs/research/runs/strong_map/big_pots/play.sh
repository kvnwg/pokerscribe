#!/bin/bash
# BIG POTS (README.md here): with three or more in after the flop our bot plays our file's move, for its thinking knows two players only. Does it win to ask other files of ours there? One of N free machines (4 cores, 15 GB of memory), $0.
# The panel's kit (../panel/play.sh) with an arm of its own; whatever is written there about stops, pushes and shares holds here too.
#   COMMIT=... MACHINE=3/17 BRANCH=claude/my-own WHERE="bot=1,2,10 second=3,4,5 small=7,8,11 think=6,9,12,13,14,15,16,17" bash docs/research/runs/strong_map/big_pots/play.sh      the test (SET=test, or nothing). It starts detached and comes back at once
#   bash docs/research/runs/strong_map/big_pots/play.sh look      what it is doing
#   bash docs/research/runs/strong_map/big_pots/play.sh stop      stops it: at most the block in play is lost
# In the queue (../../queue/README.md): MACHINE={N}/17 COMMIT={COMMIT} WHERE=bot=1,2,10~~second=3,4,5~~small=7,8,11~~think=6,9,12,13,14,15,16,17 kit docs/research/runs/strong_map/big_pots/play.sh
# The same start line goes on after any stop. It runs from a tree of its own that holds COMMIT to the letter, and touches no other work of the machine: a push lays its rows on top of what BRANCH (at REMOTE, origin if it isn't named) holds, and nothing else.
# It builds `forks` and `think_clock`, checks the files against their sha256 (../panel/advisers.txt), plays its share of the set and ends, or when MINUTES (600) are over, counted anew after each start, or at UNTIL (2027-01-01T12:00Z). The rows go to BRANCH every 15 minutes, UNREAD.
# MADE=yes: the files that are asked are this machine's own copies, made by ../advisers.sh; ~/bots/NAME/small.bps is taken as it is, and its sha256 goes into the rows.
# WHERE: which machine plays which table, each machine one; it is then the same as TABLES=second MACHINE=1/3 for the first of the three that play `second`. `look` and `stop` remember it.
# TABLES=bot (or second,small,think ...): only these tables. Only their files are asked for, the shares are counted within them (1/2 and 2/2 for the machines that play `bot`, 1/7 to 7/7 for those that play the others), and folder and pack have their names in them: say TABLES= with look and stop too.
# EVENINGS=...: how many a table (the test: 120). ROWS_OF=claude/another: takes the rows of the same share from the branch of a machine that is gone, and goes on from there.
# SET=try: a few evenings on practice seeds, never counted; read.py says the noise and the hours from them. ARMS=mean-many,pair-many: which arms of arms.txt (without it, the first).
# The lab's try: LAB=1 with FIVE, FIVE_CARDS, PATCH, ADVISERS (a table like ../panel/advisers.txt with a path in the place of the sha256 and a folder in the place of the groups' name), any of BOT, SMALL, SECOND with their _CARDS (one that isn't named is left out), BIN, and any of SIZE, HANDS, EVERY, CLOCK, FOLDER.
set -uo pipefail; ARMS=${ARMS:-} TABLES=${TABLES:-}
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
fail() { echo "NOT STARTED: $*"; exit 1; }
case "${SET:=test}" in test) EVENINGS=${EVENINGS:-120};; try) EVENINGS=${EVENINGS:-8};; *) fail "SET=test or SET=try";; esac
J=docs/research/runs/strong_map/big_pots; rows_of() { grep -v '^#' "$1"; }
ALL=$(rows_of $J/arms.txt | awk '{print $2}' | tr '\n' ' ') ARMS_HERE= TAG=; ARMS=${ARMS:-${ALL%% *}}
while read -r letter arm _; do for x in ${ARMS//,/ }; do [ "$x" != "$letter" ] && [ "$x" != "$arm" ] || { ARMS_HERE+="$arm "; TAG+=$letter; }; done; done < <(rows_of $J/arms.txt)      # always in the file's order
[ "$(wc -w <<< "$ARMS_HERE")" = "$(wc -w <<< "${ARMS//,/ }")" ] && [ -z "$(tr ' ' '\n' <<< "$ARMS_HERE" | grep . | uniq -d)" ] || fail "ARMS=a or a,b: letters or names of arms.txt, each once"
[ "$ARMS_HERE" != "${ALL%% *} " ] || TAG=
# Whoever is told WHERE plays one table with the others of its row; where `look` and `stop` aren't told, they take what the last start was told.
if [ -n "${WHERE:-}" ] && [ "${1:-}" != run ] && [[ "${MACHINE:-}" =~ ^([0-9]+)/[0-9]+$ ]]; then
  me=${BASH_REMATCH[1]} TABLES=; for x in $WHERE; do IFS=, read -ra all <<< "${x#*=}"; for k in "${!all[@]}"; do [ "${all[k]}" != "$me" ] || { [ -z "$TABLES" ] || fail "WHERE: machine $me is there twice"; TABLES=${x%%=*} MACHINE=$((k + 1))/${#all[@]}; }; done; done
  [ -n "$TABLES" ] || fail "WHERE: machine $me isn't in it"; echo "$TABLES" > "$HOME/big-pots-$SET.table"
elif [ -n "${1:-}" ] && [ "$1" != run ] && [ -z "$TABLES" ] && [ -s "$HOME/big-pots-$SET.table" ]; then TABLES=$(cat "$HOME/big-pots-$SET.table"); fi
TABLES_HERE= AT=
for t in second small think bot; do for x in ${TABLES//,/ }; do [ "$x" != $t ] || { TABLES_HERE+="$t " AT+=${AT:+-}$t; }; done; done
[ "$(wc -w <<< "$TABLES_HERE")" = "$(wc -w <<< "${TABLES//,/ }")" ] && [ -z "$(tr ' ' '\n' <<< "$TABLES_HERE" | grep . | uniq -d)" ] || fail "TABLES=bot, or second,small,think: each once"
if [ -z "$AT" ] || [ "$AT" = second-small-think-bot ]; then TABLES_HERE="second small think bot " AT=; fi
sits() { [[ " $TABLES_HERE" == *" $1 "* ]]; }      # is this table played here?
OWN=big-pots-$SET${TAG:+-$TAG}${AT:+-$AT}; KEEP=refs/kit/$OWN
[[ "${MADE:-no}" =~ ^(yes|no)$ ]] || fail "MADE=yes, or nothing"
export SET EVENINGS ARMS MADE=${MADE:-no} TABLES W="${FOLDER:-${HOME:?}/$OWN}"; export OUT="${W:?}/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$1/pid" ] && [ -r "/proc/$(cat "$1/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$1/pid")/cmdline" 2>/dev/null | grep -q "strong_map/.*/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "blocks at each table: $(for t in $TABLES_HERE; do echo -n "$t $(ls "$OUT" | grep -c "^$t-[0-9]*.jsonl$"), "; done)now $(date -u +%H:%M) UTC"; runs "$W" && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs "$W" || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs "$W" && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0      # a block that was in play is written over
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/12"
[[ "$EVENINGS" =~ ^[0-9]+$ ]] && [ $((EVENINGS % 4)) = 0 ] || fail "EVENINGS=... a multiple of 4"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T12:00Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH; PACK=$J/rows/$SET/machine-$M-of-$N${TAG:+-$TAG}${AT:+-$AT}.tar.xz

branch() { # what a branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$1") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$1:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index                                       # not the tree's own
  for wait in 2 4 8 16 0; do
    branch "$BRANCH" 2>> "$W/push.txt" && git read-tree $KEEP && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p $KEEP -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
place() { # WHAT SHA256 PLACE...: the first place that holds the very file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # NAME SHA256 BUILD...: the folder with the card groups, built if it isn't there (k200: about 20 minutes). SHA256: the river table's, or `flop:` and the flop table's; `any`: whatever that build gives (a file isn't played with other groups than its own)
  local name=$1 sha=${2#flop:} what=river d; [ "$sha" = "$2" ] && [ $sha != any ] || what=flop; shift 2
  good() { [ -f "$1/$what.abs" ] && { [ $sha = any ] || [ "$(sha256sum "$1/$what.abs" | cut -d ' ' -f 1)" = "$sha" ]; }; }
  for d in "$HOME/abstraction" "$HOME"/*/cards "$HOME/queue/rivers/abstraction"; do good "$d/$name" && { echo "$d/$name"; return 0; }; done
  d=$W/cards/$name-$(date +%s); mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1 &&
    good "$d" && mv "$d" "$W/cards/$name" && echo "$W/cards/$name" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs "$W" || { echo "It runs already."; exit 0; }
  for old in "$HOME"/two-files*/ "$HOME"/panel-*/ "$HOME"/big-pots-*/; do [ "${old%/}" = "$W" ] || ! runs "${old%/}" || fail "another kit of this kind still runs here, in $old: stop that one first, by its own play.sh stop"; done
  rm -f "${W:?}/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/big-pots-tree $COMMIT; and the start line from there"
  for from in ${ROWS_OF:-} "$BRANCH"; do      # what is there already, here or on a branch, isn't played again
    branch "$from" || fail "the branch $from can't be asked for"
    ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  done
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE, $SET: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="BIG POTS, ${SET^^}, ${TAG:+ARMS $TAG, }${AT:+TABLES $AT, }${LAB:+LAB, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${LAB:-}" ]; then
  unset SIZE HANDS CLOCK BOT SMALL SECOND
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  ! sits bot || { BOT=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/{pieces,told,braver,thinker}-exam/B/B-small.plcp ~/bots/outside/*.plcp ~/exam-four-rows/B/B-small.plcp) && BOT_CARDS=$(dirname "$(readlink -f "$BOT")")/buckets-200 && [ -d "$BOT_CARDS" ] || stop "the outside bot or its cards are missing"; }
  ! sits small || { SMALL=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) || stop "small is missing"
  SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || stop "the cards of small are missing"; }
  ! sits second || { SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) || stop "second is missing"
  SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || stop "the cards of second are missing"; }
  (cd engine && cargo build -q --release -p exam --example forks && cargo build -q --release -p search --example think_clock) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
# Whoever is asked in one of these arms: his file, his card groups, his sha256.
declare -A HIS GROUPS_OF SHA
while read -r name sum groups build; do
  rows_of $J/arms.txt | awk -v here=" $ARMS_HERE " 'index(here, " " $2 " ")' | grep -qw -- "$name" || continue
  if [ -n "${LAB:-}" ]; then HIS[$name]=$sum GROUPS_OF[$name]=$groups
  else
    if [ "$MADE" = yes ]; then HIS[$name]=~/bots/$name/small.bps; [ -s "${HIS[$name]}" ] || stop "$name isn't made here yet: ../advisers.sh"
    else HIS[$name]=$(place "$name" "$sum" ~/bots/"$name"/small.bps ~/bots/"$name"/strategy.bps ~/bots/"$name"/*.bps) || stop "$name is missing"; fi
    GROUPS_OF[$name]=$(cards "$groups" any $build) || stop "the card groups of $name are missing"
  fi
  SHA[$name]=$(sha256sum "${HIS[$name]}" | cut -d ' ' -f 1)
done < <(rows_of "${ADVISERS:-$J/../panel/advisers.txt}")
O="read=never-all-in+near-all-in&map=1"; T="read=never-all-in+near-all-in+tiny-first&map=1"; P="$PATCH?from=1.6"
# Our best bot to the letter (exam/told/FROZEN_NEXT.md): its file with the mend, its council, told that it sits alone, and its thinking.
FILE="patched:blueprint:$FIVE?tables=$FIVE_CARDS&$T|$P"
COUNCIL="council:$FIVE?tables=$FIVE_CARDS&$T&patch=$P&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off"
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01&unless=lost@$FILE"
# Each arm is this bot with other files asked where three or more were in when the street began, and nowhere else, while its council is shut (SHUT), less the bot itself.
declare -A WORDS SHUT SHAS HOW
while read -r _ arm all; do
  read -r form who <<< "$all"; its='' shas=''
  for x in $who; do its+="&adviser-and=${HIS[$x]:-}?tables=${GROUPS_OF[$x]:-}"; shas+="${shas:++}$x=${SHA[$x]:-}"; done
  words="adviser=${its#&adviser-and=}&adviser-form=$form&adviser-many=only" shut="&adviser-when=shut" how="$form with three or more in"
  WORDS[$arm]=$words SHUT[$arm]=$shut SHAS[$arm]=$shas HOW[$arm]=$how
done < <(rows_of $J/arms.txt)
ARMS=; for a in $ARMS_HERE; do ARMS+="${ARMS:+,}more:both:hands=posterior@river:$COUNCIL|over:${WORDS[$a]}${SHUT[$a]}&$THINK than both:hands=posterior@river:$COUNCIL|over:$THINK"; done
# Who is asked goes into the rows; a machine that has other files than the rows from before doesn't play on.
who=$(for a in $ARMS_HERE; do echo "{\"arm\":\"$a\",\"how\":\"${HOW[$a]}\",\"asks\":\"${SHAS[$a]}\"}"; done)
[ ! -s "$OUT/arms.jsonl" ] || [ "$(cat "$OUT/arms.jsonl")" = "$who" ] || stop "the rows from before asked other files"
echo "$who" > "$OUT/arms.jsonl"; echo "{\"set\":\"$SET\",\"evenings\":$EVENINGS,\"made\":\"$MADE\"}" > "$OUT/set.jsonl"
declare -A TABLE=([bot]="${BOT:+strong:plcp:$BOT?tables=${BOT_CARDS:-}}" [small]="${SMALL:+strong:blueprint:$SMALL?tables=${SMALL_CARDS:-}&$O}" [second]="${SECOND:+strong:blueprint:$SECOND?tables=${SECOND_CARDS:-}&$O}"
  [think]="minds:over:$THINK")      # five of our own bot with its council shut, which among five of its kind it is
[ -z "${LAB:-}" ] || [[ "${BOT:-}" != *.bps ]] || TABLE[bot]="strong:blueprint:$BOT?tables=$BOT_CARDS&$O"      # any file of ours in the outside bot's place
for t in "${!TABLE[@]}"; do sits "$t" || TABLE[$t]=; done
play() { # WHAT SEED FIRST COUNT HANDS
  "$BIN/examples/forks" --plain "$FILE" --arms "$ARMS" --seed "$2" --table "${TABLE[$1]}" --first "$3" --count "$4" --hands "$5" --pairs 150 --ways all --own-parts 40 --last-cards 24 --from-three yes --each no --steps yes --threads 4 < /dev/null; }
declare -A SEED=([test]=1322641 [try]=1322651)
# Before anything else forty hands of practice with every arm: a file, a card group or a word that isn't right shows here, in the first minutes.
for t in second bot small think; do [ -z "${TABLE[$t]}" ] || break; done
[ -e "$W/works" ] || { play $t 1322660 0 1 40 > "$W/first.txt" 2> "$W/first-said.txt" && [ -s "$W/first.txt" ] && touch "$W/works" && say "the first forty hands of practice played, with ${ARMS_HERE% } at $t"; } || stop "the first hands didn't play: $(tail -c 200 "$W/first-said.txt" | tr '\n' ' ')"
# The clock, on machine 1 of those that have the table `think`: 30 hands with a decision of three or more in, one move after the other, with nothing else running. (Without the council the words of SHUT have nothing to ask for: it is always shut.)
clock() {
  local n=${CLOCK:-30} f=$OUT/clock w PICK=${ARMS_HERE%% *}; [ "$SET" = test ] && [ "$M" = 1 ] && sits think && [ ! -s "$f-$PICK.jsonl" ] || return 0
  "$BIN/examples/think_clock" crowds "over:$THINK" 1322645 "$n" "$W/spots.jsonl" 2>> "$W/clock.txt" || return 1
  for w in today "$PICK"; do
    [ -s "$f-$w.jsonl" ] || { "$BIN/examples/think_clock" play "over:$([ $w = today ] || echo "${WORDS[$w]}&")$THINK" "$W/spots.jsonl" - 0 "$n" 1 > "$f-$w.part" 2>> "$W/clock.txt" && mv "$f-$w.part" "$f-$w.jsonl"; } || return 1
  done; }
# The blocks, in one list for all machines: WHAT:SEED:FIRST:COUNT, each table EVENINGS evenings from number 1,000 on.
blocks() {
  local e t x=${SIZE:-4} s=${SEED[$SET]}
  for ((e = 0; e < EVENINGS; e += x)); do for t in second:1 small:2 think:3 bot:0; do ! sits "${t%:*}" || echo "${t%:*}:$((s + ${t#*:})):$((1000 + e)):$x"; done; done; }
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
wrong=; clock || { wrong="the clock"; say "THE CLOCK DIDN'T RUN: $(tail -c 150 "$W/clock.txt" | tr '\n' ' ')"; }
i=0 have=0 due=0 longest=0; say "it plays until $(date -u -d "@$end" +%FT%H:%MZ) at the latest"
while IFS=: read -r what seed first count; do
  mine=$(((i + i / N) % N + 1)); i=$((i + 1)); [ $mine = "$M" ] && [ -n "${TABLE[$what]}" ] || continue        # of every N blocks each machine gets one, and each time the next, so that no table hangs on one machine
  f=$OUT/$what-$first; due=$((due + 1))
  [ ! -s "$f.jsonl" ] || { have=$((have + 1)); continue; }
  at=$(date +%s); [ $((at + longest)) -lt "$end" ] || continue
  for again in 1 2; do play "$what" "$seed" "$first" "$count" "${HANDS:-150}" > "$f.part" 2> "$f.txt" && [ -s "$f.part" ] && mv "$f.part" "$f.jsonl" && break; done
  if [ -s "$f.jsonl" ]; then have=$((have + 1)); echo "$(date -u +%FT%TZ) $(basename "$f") $(($(date +%s) - at)) s" >> "$W/steps.txt"; else wrong="$(basename "$f"): $(tail -c 150 "$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; mv "$f.txt" "$f.part.txt"; fi
  took=$(($(date +%s) - at)); [ $took -le $longest ] || longest=$took
done < <(blocks)
all="ALL ITS ROWS ARE THERE, $have blocks"; [ $have = $due ] || all="NOT ALL, $have OF ITS $due BLOCKS ARE THERE. The start line goes on"
say "over: $all"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $all$([ -z "$wrong" ] || echo ", ONE CRASHED: ${wrong:0:120}")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1
