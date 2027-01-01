#!/bin/bash
# THE PANEL (README.md here): which files of ours should be asked beside our best bot's own, and how should they be heard? One of N free machines (4 cores, 15 GB of memory), $0.
#   SET=pick COMMIT=... MACHINE=1/12 BRANCH=claude/my-own bash docs/research/runs/strong_map/panel/play.sh                   the first set, all arms of arms.txt. It starts detached and comes back at once
#   SET=check PICK=mean-of-four EVENINGS=280 COMMIT=... (the same words) bash docs/research/runs/strong_map/panel/play.sh    the second set, fresh evenings, the picked arm alone
#   SET=pick bash docs/research/runs/strong_map/panel/play.sh look                                                           what it is doing (SET=check for the other)
#   SET=pick bash docs/research/runs/strong_map/panel/play.sh stop                                                           stops it: at most the block in play is lost
# The same start line goes on after any stop. It runs from a tree of its own that holds COMMIT to the letter, and touches no other work of the machine: a push lays its rows on top of what BRANCH (at REMOTE, origin if it isn't named) holds, and nothing else.
# It builds `forks` and `think_clock`, checks the files against their sha256 (advisers.txt), plays its share of the set and ends, or when MINUTES (600) are over, counted anew after each start, or at UNTIL (2027-01-01T06:00Z). The rows go to BRANCH every 15 minutes, UNREAD.
# MADE=yes: near, elder, other and coarse are this machine's own copies, made by ../advisers.sh; ~/bots/NAME/small.bps is taken as it is, and its sha256 goes into the rows.
# ARMS=h (or b,c,d ...): only these arms, by letter or name. Their rows join the others': the same evenings, the same cards, the same figures. A machine needs only the files that its arms use, so h plays without near, elder, other and coarse. Folder and pack have the letters in their names: say ARMS= with look and stop too.
# TABLES=bot (or second,small,think ...): only these tables. Only their files are asked for, the shares are counted within them (1/2 and 2/2 for the machines that play `bot`, 1/7 to 7/7 for those that play the others), and folder and pack have their names in them: say TABLES= with look and stop too.
# TURN=yes: the arms that lean (`late` in arms.txt) do it on the turn too, and not on the river alone. All machines of a set alike; the rows say it, and read.py takes no set with both.
# EVENINGS=...: how long the check is; read.py says it with the pick, and again if the check has to be longer. ROWS_OF=claude/another: takes the rows of the same share from the branch of a machine that is gone, and goes on from there.
# SET=inside: the evenings of ../../lean_on_several/evenings (its own arms.txt, seeds and rows; 80 evenings a table unless EVENINGS says otherwise). ARMS, TABLES, TURN, MADE as for the pick. Every arm there is held straight against its first one,
# tonight's form, in one chair, both with the council of tonight's exam (MORE). TABLES=formula,amateur,learned: the exam's three weak kinds, evenings of 300 hands; TABLES=thinker: five strangers who think (the file `second` with our thinking, without our brake); all four only where they are named.
# LESS_THAN=half-free: what the arms of SET=inside are held against in place of the first one; SEED_AT=1323051: that second set's own cards. Newer words in its arms.txt: `late:flop` leans on all three streets, `files` after them: he goes on from a round's end as the file does that he is;
# `mean:flop:1:0.5 near elder`: on the flop the files' own move from a mean lead of an error and half a blind; `mean:flop+turn+river:1::0.01`: on all three streets, but only among the moves that the thinking itself makes at least once in 100; `:pick=0.01`, a form's last word: that choice made inside the solve, without play-outs; `book lean75`: our play before the flop from that page of ../../book/REAL.md (BOOKS, ~/queue/book unless it is named).
# SET=try: a few evenings of all arms on practice seeds, never counted; read.py says the noise and the hours from them.
# The lab's try: LAB=1 with FIVE, FIVE_CARDS, PATCH, ADVISERS (a table like advisers.txt with a path in the place of the sha256 and a folder in the place of the groups' name), any of BOT, SMALL, SECOND with their _CARDS (one that isn't named is left out), BIN, and any of SIZE, HANDS, EVERY, CLOCK.
set -uo pipefail; ARMS=${ARMS:-} TABLES=${TABLES:-}
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
fail() { echo "NOT STARTED: $*"; exit 1; }
case "${SET:-}" in pick) EVENINGS=${EVENINGS:-120};; check) EVENINGS=${EVENINGS:-};; try) EVENINGS=${EVENINGS:-8};; inside) EVENINGS=${EVENINGS:-80};; *) fail "SET=pick, SET=check, SET=inside or SET=try";; esac
J=docs/research/runs/strong_map/panel; rows_of() { grep -v '^#' "$1"; }
F=$J/arms.txt ROWS=$J/rows/$SET-2; [ "$SET${OF:-}" != inside ] && [ "${OF:-}" != inside ] || { F=docs/research/runs/lean_on_several/evenings/arms.txt ROWS=docs/research/runs/lean_on_several/evenings/rows; }      # OF=inside beside SET=try: a try of those arms
ALL=$(rows_of $F | awk '{print $2}' | tr '\n' ' ') ARMS_HERE= TAG=; [ "$SET" != check ] || ARMS=
while read -r letter arm _; do for x in ${ARMS//,/ }; do [ "$x" != "$letter" ] && [ "$x" != "$arm" ] || { ARMS_HERE+="$arm "; TAG+=$letter; }; done; done < <(rows_of $F)      # always in the file's order
[ "$(wc -w <<< "$ARMS_HERE")" = "$(wc -w <<< "${ARMS//,/ }")" ] && [ -z "$(tr ' ' '\n' <<< "$ARMS_HERE" | grep . | uniq -d)" ] || fail "ARMS=h, or b,c,d: letters or names of arms.txt, each once"
if [ -z "$ARMS_HERE" ] || [ "$ARMS_HERE" = "$ALL" ]; then ARMS_HERE=$ALL TAG=; fi
TABLES_HERE= AT=
WEAK=; [ "$SET${OF:-}" != inside ] && [ "${OF:-}" != inside ] || WEAK="formula amateur learned"
for t in second small think bot ${WEAK:+$WEAK thinker}; do for x in ${TABLES//,/ }; do [ "$x" != $t ] || { TABLES_HERE+="$t " AT+=${AT:+-}$t; }; done; done
[ "$(wc -w <<< "$TABLES_HERE")" = "$(wc -w <<< "${TABLES//,/ }")" ] && [ -z "$(tr ' ' '\n' <<< "$TABLES_HERE" | grep . | uniq -d)" ] || fail "TABLES=bot, or second,small,think: each once"
if [ -z "$AT" ] || [ "$AT" = second-small-think-bot ]; then TABLES_HERE="second small think bot " AT=; fi
sits() { [[ " $TABLES_HERE" == *" $1 "* ]]; }      # is this table played here?
OWN=panel-2-$SET${OF:+-$OF}${TAG:+-$TAG}${AT:+-$AT}; KEEP=refs/kit/$OWN
[[ "${MADE:-no} ${TURN:-no}" =~ ^(yes|no)\ (yes|no)$ ]] || fail "MADE=yes and TURN=yes, or nothing"
export SET EVENINGS MADE=${MADE:-no} TURN=${TURN:-no} W="${W:-${HOME:?}/$OWN}"; export OUT="${W:?}/out"; mkdir -p "$OUT"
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
[[ "$EVENINGS" =~ ^[0-9]+$ ]] && [ $((EVENINGS % 4)) = 0 ] || fail "EVENINGS=... as read.py said it, a multiple of 4"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T06:00Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
[ "$SET" != check ] || { [[ " $ALL" == *" ${PICK:-none} "* ]] || fail "PICK=... the arm that read.py picked, one of: $ALL"; ARMS_HERE=$PICK; }
export COMMIT MACHINE BRANCH; PACK=$ROWS/machine-$M-of-$N${TAG:+-$TAG}${AT:+-$AT}.tar.xz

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
  for d in "$HOME/abstraction" "$HOME/braver-exam/cards" "$HOME/thinker-exam/cards" "$HOME/told-alone/cards" "$HOME/real-cheat/cards" "$HOME/two-files/cards" "$HOME/two-files-2/cards" "$HOME"/panel-*/cards "$W/cards"; do good "$d/$name" && { echo "$d/$name"; return 0; }; done
  d=$W/cards/$name-$(date +%s); mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1 &&
    good "$d" && mv "$d" "$W/cards/$name" && echo "$W/cards/$name" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs "$W" || { echo "It runs already."; exit 0; }
  for old in "$HOME"/two-files*/ "$HOME"/panel-*/; do [ "${old%/}" = "$W" ] || ! runs "${old%/}" || fail "another kit of this kind still runs here, in $old: stop that one first, by its own play.sh stop"; done
  rm -f "${W:?}/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/panel-tree-3 $COMMIT; and the start line from there"
  for from in ${ROWS_OF:-} "$BRANCH"; do      # what is there already, here or on a branch, isn't played again
    branch "$from" || fail "the branch $from can't be asked for"
    ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  done
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE, $SET: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="THE PANEL, ${SET^^}, ${TAG:+ARMS $TAG, }${AT:+TABLES $AT, }${LAB:+LAB, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${LAB:-}" ]; then
  unset SIZE HANDS CLOCK BOT SMALL SECOND
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
  ! sits bot || { BOT=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/braver-exam/B/B-small.plcp ~/thinker-exam/B/B-small.plcp ~/bots/outside/*.plcp) && BOT_CARDS=${BOT%/*}/buckets-200 && [ -d "$BOT_CARDS" ] || stop "the outside bot or its cards are missing"; }
  ! sits small || { SMALL=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/stranger/strategy.bps ~/bots/stranger/*.bps) || stop "small is missing"
  SMALL_CARDS=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || stop "the cards of small are missing"; }
  ! sits second && ! sits thinker || { SECOND=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/strategy.bps ~/bots/second/*.bps) || stop "second is missing"
  SECOND_CARDS=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || stop "the cards of second are missing"; }
  (cd engine && cargo build -q --release -p exam --example forks && cargo build -q --release -p search --example think_clock) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release
fi
# Whoever is asked in one of these arms: his file, his card groups, his sha256.
declare -A HIS GROUPS_OF SHA
while read -r name sum groups build; do
  rows_of $F | awk -v here=" $ARMS_HERE " 'index(here, " " $2 " ")' | grep -qw -- "$name" || continue
  if [ -n "${LAB:-}" ]; then HIS[$name]=$sum GROUPS_OF[$name]=$groups
  else
    if [ "$MADE" = yes ]; then HIS[$name]=~/bots/$name/small.bps; [ -s "${HIS[$name]}" ] || stop "$name isn't made here yet: ../advisers.sh"
    else HIS[$name]=$(place "$name" "$sum" ~/bots/"$name"/small.bps ~/bots/"$name"/strategy.bps ~/bots/"$name"/*.bps) || stop "$name is missing"; fi
    GROUPS_OF[$name]=$(cards "$groups" any $build) || stop "the card groups of $name are missing"
  fi
  SHA[$name]=$(sha256sum "${HIS[$name]}" | cut -d ' ' -f 1)
done < <(rows_of "${ADVISERS:-$J/advisers.txt}")
O="read=never-all-in+near-all-in&map=1"; T="read=never-all-in+near-all-in+tiny-first&map=1"; P="$PATCH?from=1.6"
# Our best bot to the letter (exam/told/FROZEN_NEXT.md): its file with the mend, its council, told that it sits alone, and its thinking.
FILE="patched:blueprint:$FIVE?tables=$FIVE_CARDS&$T|$P"
COUNCIL="council:$FIVE?tables=$FIVE_CARDS&$T&patch=$P&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off"
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01&unless=lost@$FILE"
MORE=; [ -z "$WEAK" ] || MORE="&deals=2&margin=0.7"      # what tonight's exam adds to the council (../../exam/pieces)
# Each arm is this bot with other files asked, or leant on, while its council is shut (SHUT), less the bot itself; all arms on the same cards.
declare -A WORDS SHUT SHAS HOW
FIRST_ARM=$(rows_of $F | awk 'NR==1{print $2}')
while read -r _ arm all; do
  [[ " $ARMS_HERE${LESS_THAN:-$FIRST_ARM} " == *" $arm "* ]] || continue      # what neither plays here nor stands on the other side needn't be on this machine
  words='' shut='' shas='' how=''
  while read -r form who; do
    street=river; [[ "$form" != *:late* ]] || [ "$TURN" = no ] || street=turn+river; [[ "$form" != *:flop* ]] || street=flop+turn+river
    pick=; [[ "$form" != *:pick=* ]] || { pick=${form##*:pick=} form=${form%:pick=*}; pick="&lean-pick=${pick/-/:}"; }      # the last word (pick=0.01, or pick=0.01-flop for one round alone): of the moves that the leaning solve mixes, each at least so often, the one that wins the most from the files is made
    mend=; while [[ "$form" =~ :(blank|lost|(least|share)=[0-9.]+(-[a-z+]+)?)$ ]]; do one=${BASH_REMATCH[1]/blank/blank=today} one=${one/lost/lost=out} form=${form%"${BASH_REMATCH[0]}"}; mend="&lean-${one/-/:}$mend"; done      # before pick: where leaning says nothing today's thinking answers (blank); a file that can't follow the hand is left out (lost); moves that it makes more rarely than that aren't made (least=0.05, or least=0.05-flop for one round alone); another trust for one round (share=0.9-flop)
    ends=; while [[ "$form" =~ :(ends|files|hand)(-flop|-turn)?$ ]]; do      # from a round's end he goes on as our file does (ends) or as the file does that he is (files), with the same chance, or he is one of the files for that whole round (hand); files-flop: from the flop's end alone, and another word for the turn may follow
      ends="&lean-ends=${BASH_REMATCH[1]/ends/on}${BASH_REMATCH[2]/-/:}$ends" form=${form%"${BASH_REMATCH[0]}"}; done
    brake=; [[ "$form" != *:inside ]] || brake="inside=$street&"; [[ "$form" != *:all ]] || brake="inside=flop+turn+river&"      # the brake stands inside the solves of these streets, whether they lean or not
    free=; [[ "$form" != *:free ]] || free="&lean-known=0"      # the solves that lean have no brake at all
    word=adviser-and; [[ "$form" != lean=* ]] || word=lean-on
    its=; for x in $who; do its+="&$word=${HIS[$x]:-}?tables=${GROUPS_OF[$x]:-}"; [[ "+$shas=" == *"+$x="* ]] || shas+="${shas:++}$x=${SHA[$x]:-}"; done
    case $form in
      book) at=${BOOKS:-$HOME/queue/book}/$who.book; [ -s "$at" ] || stop "the book $who isn't here"; words+="${words:+&}book=$at" shas+="${shas:++}$who=$(sha256sum "$at" | cut -d ' ' -f 1)" how+="${how:+, }the book $who";;
      sizes) words+="${words:+&}more-turn=$who&more-river=$who" how+="${how:+, }our own chair also bets $who of the pot on the turn and the river";;
      mean:*) IFS=: read -r _ street lead blinds among <<< "$form"; words+="${words:+&}adviser=${its#&adviser-and=}&adviser-form=mean&adviser-streets=$street&adviser-lead=$lead${blinds:+&adviser-blinds=$blinds}${among:+&adviser-among=$among}" shut+="&adviser-when=shut"
        how+="${how:+, }the files' own move on the $street from a lead of $lead errors${blinds:+ and $blinds blinds}${among:+, only among its own moves from $among on}";;
      lean=*) form=${form%%:*} words+="${words:+&}$brake$form&lean-streets=$street$free$mend$ends$pick$its" shut+="&lean-when=shut" how+="${how:+, }$form on ${street//+/ and }${brake:+, ${brake%&}}${free/&/, }${mend/&/, }${ends/&/, }${pick/&/, }";;
      many:*) words+="${words:+&}adviser=${its#&adviser-and=}&adviser-form=${form#many:}&adviser-many=only" shut+="&adviser-when=shut" how+="${how:+, }asked by ${form#many:} with three or more in";;      # ../big_pots: the other files are asked where the thinking doesn't think
      *) words+="${words:+&}adviser=${its#&adviser-and=}&adviser-form=$form" shut+="&adviser-when=shut" how+="${how:+, }$form";;
    esac
  done <<< "${all// + /$'\n'}"
  WORDS[$arm]=$words SHUT[$arm]=$shut SHAS[$arm]=$shas HOW[$arm]=$how
done < <(rows_of $F)
bot() { echo "both:hands=posterior@river:$COUNCIL$MORE|over:${1:+${WORDS[$1]}${SHUT[$1]}&}$THINK"; }      # with an arm, or the bot itself
LESS=; [ -z "$WEAK" ] || { LESS=${LESS_THAN:-$FIRST_ARM}; [[ " $ARMS_HERE" != *" $LESS "* ]] || stop "$LESS is what the others are held against: ARMS= without it"; }
ARMS=; for a in $ARMS_HERE; do ARMS+="${ARMS:+,}more:$(bot $a) than $(bot $LESS)"; done
# Who is asked goes into the rows; a machine that has other files than the rows from before doesn't play on.
who=$(for a in $ARMS_HERE; do echo "{\"arm\":\"$a\",\"how\":\"${HOW[$a]}\",\"asks\":\"${SHAS[$a]}\"}"; done)
[ ! -s "$OUT/arms.jsonl" ] || [ "$(cat "$OUT/arms.jsonl")" = "$who" ] || stop "the rows from before asked other files"
echo "$who" > "$OUT/arms.jsonl"; echo "{\"set\":\"$SET\",\"evenings\":$EVENINGS,\"made\":\"$MADE\"${LESS:+,\"less\":\"$LESS\"}}" > "$OUT/set.jsonl"
declare -A TABLE=([bot]="${BOT:+strong:plcp:$BOT?tables=${BOT_CARDS:-}}" [small]="${SMALL:+strong:blueprint:$SMALL?tables=${SMALL_CARDS:-}&$O}" [second]="${SECOND:+strong:blueprint:$SECOND?tables=${SECOND_CARDS:-}&$O}"
  [formula]=formula [amateur]=amateur [learned]=learned
  [think]="minds:over:$THINK"      # five of our own bot with its council shut, which among five of its kind it is
  [thinker]="${SECOND:+minds:over:${THINK%%&known=*}@blueprint:$SECOND?tables=${SECOND_CARDS:-}&$O}")      # five strangers who think: the file `second`, and our thinking without our brake on top of it
[ -z "${LAB:-}" ] || [[ "${BOT:-}" != *.bps ]] || TABLE[bot]="strong:blueprint:$BOT?tables=$BOT_CARDS&$O"      # any file of ours in the outside bot's place
for t in "${!TABLE[@]}"; do sits "$t" || TABLE[$t]=; done
play() { # WHAT SEED FIRST COUNT HANDS
  local how="--hands $5 --pairs 150 --ways all --own-parts 40 --last-cards 24"
  case $1 in formula|learned) how="--players 1316691 --hands $(($5 * 2)) --pairs 20 --ways own --own-parts 20 --whole-from 10";; amateur) how="--players 1316691 --hands $(($5 * 2)) --pairs 20 --ways own --own-parts 20 --whole-from 5";; esac      # as the exam plays them
  "$BIN/examples/forks" --plain "$FILE" --arms "$ARMS" --seed "$2" --table "${TABLE[$1]}" --first "$3" --count "$4" $how --each no --steps yes --threads 4 < /dev/null; }
declare -A SEED=([pick]=1322142 [check]=1322146 [try]=1322163 [inside]=${SEED_AT:-1323041})
# Before anything else two hands of practice with every arm: a file, a card group or a word that isn't right shows here, in the first minutes.
for t in second bot small think $WEAK thinker; do [ -z "${TABLE[$t]}" ] || break; done
[ -e "$W/works" ] || { play $t 1322170 0 1 2 > "$W/first.txt" 2> "$W/first-said.txt" && [ -s "$W/first.txt" ] && touch "$W/works" && say "the first two hands of practice played, with ${ARMS_HERE% } at $t"; } || stop "the first hands didn't play: $(tail -c 200 "$W/first-said.txt" | tr '\n' ' ')"
# The clock, with the check, on machine 1 alone: 30 hands, one move after the other, with nothing else running. (Without the council the words of SHUT have nothing to ask for: it is always shut.)
clock() {
  local n=${CLOCK:-30} f=$OUT/clock w; [ "$SET" = check ] && [ "$M" = 1 ] && sits think && [ ! -s "$f-$PICK.jsonl" ] || return 0
  "$BIN/examples/think_clock" spots "over:$THINK" 1322141 "$n" "$W/spots.jsonl" 2>> "$W/clock.txt" || return 1
  for w in today "$PICK"; do
    [ -s "$f-$w.jsonl" ] || { "$BIN/examples/think_clock" play "over:$([ $w = today ] || echo "${WORDS[$w]}&")$THINK" "$W/spots.jsonl" - 0 "$n" 1 > "$f-$w.part" 2>> "$W/clock.txt" && mv "$f-$w.part" "$f-$w.jsonl"; } || return 1
  done; }
# The blocks, in one list for all machines: WHAT:SEED:FIRST:COUNT, each table EVENINGS evenings from number 1,000 on.
blocks() {
  local e t x=${SIZE:-4} s=${SEED[$SET]}
  for ((e = 0; e < EVENINGS; e += x)); do for t in second:1 small:2 think:3 bot:0 ${WEAK:+formula:4 amateur:5 learned:6 thinker:7}; do ! sits "${t%:*}" || echo "${t%:*}:$((s + ${t#*:})):$((1000 + e)):$x"; done; done; }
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
