#!/bin/bash
# Two files, all steps of PLAN.md in one script. $0, offline, 4 cores. The same command goes on after a stop, and files that come later are taken in when it is started again.
#
#   bash two_files.sh all                    first reading: build, attacks, notes, payers, strikes, prices, chips, priced, read
#   bash two_files.sh STEP [STEP ...]        single steps, by the names below
#   FILES="td40 gr40" bash two_files.sh all  only these files
#   CANDIDATE=V:20 bash two_files.sh strong  strong tables for one candidate (a form and a level)
#   READING=2 CANDIDATE=V:20 bash two_files.sh second     second reading: fresh cards and players, prices anew, that candidate only
#
# Where the files are (the first lab's places, if nothing is said):
#   LAB=/root/weak-lab     its folder. Then BASE=$LAB/pilot/e0-time.bps TABLES=$LAB/k20 STRANGERS="$LAB/S-time.bps?tables=$LAB/k20s" PLAY=$LAB/S-time.bps
#   PRACTISED=$LAB/pilot/%-time.bps      the practised files, % is the name: td10 gr10 a10 td20 ...
#   FILES="td10 gr10 ..."  usually every one of td, gr and a that is there. td plays formula and amateur, gr learned and folk, a only gut
#   OUT=/root/two-files    where the rows go. Only small text, to be pushed: OUT/rows
#   LBR6=...               the program that attacks plain files, usually $LAB/bin/lbr6, else built here
# Sizes: SWITCH=6000 sessions a kind in chips, PRICED=40 with priced changes, FIVE=100000 deals of an attacker, PAYERS=600, STRONG=6000.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); T=${T:-4}
LAB=${LAB:-/root/weak-lab} OUT=${OUT:-/root/two-files} READING=${READING:-1}
BASE=${BASE:-$LAB/pilot/e0-time.bps} TABLES=${TABLES:-$LAB/k20} PLAY=${PLAY:-$LAB/S-time.bps} PRACTISED=${PRACTISED:-$LAB/pilot/%-time.bps}
STRANGERS=${STRANGERS-$LAB/S-time.bps?tables=$LAB/k20s} FIVE_ROWS=${FIVE_ROWS:-$LAB/pilot}
SWITCH=${SWITCH:-6000} PRICED=${PRICED:-40} FIVE=${FIVE:-100000} PAYERS=${PAYERS:-600} STRONG=${STRONG:-6000} SLOTS=${SLOTS:-16} DEALS=${DEALS:-300} WARM=${WARM:-40}
R="read=never-all-in+near-all-in"; X=$OUT/target/release; C=$OUT/rows/$READING; mkdir -p $C/{strikes,plain,payers,chips,priced,strong,lone}; cd $OUT
# Seeds (docs/research/seeds.json, council-two-files). PRACTICE=1: only practice cards, for a try-out.
if [ $READING = 1 ]; then ACT=1318651 STRIKE=1318652 PAY=1318653 CHIPS=1318654 COST=1318658 HARD=1318662 LONE=1318665 WEAK=1316633 FOLK=1317854
else ACT=1318671 STRIKE=1318672 PAY=1318673 CHIPS=1318674 COST=1318679 HARD=1318684 LONE=1318665 WEAK=1316628 FOLK=1317856; fi
if [ -n "${PRACTICE:-}" ]; then ACT=1318691 STRIKE=1318692 PAY=1318693 CHIPS=1318694 COST=1318694 HARD=1318699 LONE=1318700 WEAK=1316627 FOLK=1317849; fi

log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps-$READING.txt; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
# step NAME COMMAND...: writes rows/READING/NAME, with {} for it in the command. What is there is left alone.
step() { local f=$C/$1 a=() x; shift; [ -s "$f" ] && return; for x in "$@"; do a+=("${x//\{\}/$f.part}"); done
  "${a[@]}" > $f.log 2>&1 && mv $f.part $f && log "${f#$C/}" || stop "${f#$C/}" $f.log; }
path() { echo "${PRACTISED//%/$1}"; }
F="$BASE?tables=$TABLES&$R&map=1"
O='salt=1&home=seat'; W0="$O&pays=P&credit=7.5" W2="$O&pays=P&credit=5&agree=off&bluffs=agree"
if [ -z "${FILES:-}" ]; then FILES=; for p in 10 20 40; do for m in td gr a; do [ -s "$(path $m$p)" ] && FILES="$FILES $m$p"; done; done; fi
if [ -n "${CANDIDATE:-}" ]; then FORMS=${CANDIDATE%%:*}; FILES=$(for x in $FILES; do [ "${x//[a-z]/}" = "${CANDIDATE##*:}" ] && echo $x; done); fi
FORMS=${FORMS:-S T V}
# The words of a form: words FORM FILE c P [&more]
words() { local second="&second=$(path $2)&second-pays=$3" w; case $1 in S) w="$O&credit=5&moves=off";; T) w=${W0/pays=P/pays=$4};; V) w=${W2/pays=P/pays=$4};; esac; echo "$w$second${5:-}"; }
price() { awk -v n=$1 -v f=$2 '$1 == n && $2 == f { print $3, $4 }' $C/prices.txt; }
kinds_of() { case $1 in td*) echo formula amateur;; gr*) echo learned folk;; a*) [ $READING = 2 ] && echo gut;; esac; }
# kind: the models of the council that don't know the makers of its players, its place among the seeds, its players
table() { case $1 in formula) echo TDR 0 $WEAK;; amateur) echo GTD 1 $WEAK;; learned) echo GR 2 $WEAK;; folk) echo - 3 $FOLK;; gut) echo - 4 $WEAK;; esac; }
sit() { local w=$1; [ $2 = - ] || w=${w/home=seat/home=seat&kinds=$2}; echo "$w"; }
room() { $X/examples/room --file "$F" --threads $T "$@"; }

build() {
  (cd $ROOT/engine && export CARGO_TARGET_DIR=$OUT/target CARGO_INCREMENTAL=0 && cargo build --release -p council --example room --example warm --example strike --example planner --example lone && { [ -s "${LBR6:-$LAB/bin/lbr6}" ] || cargo build --release -p lbr6 --bins; }) > build.log 2>&1 || stop build build.log
  python3 -c 'import numpy' 2>/dev/null || pip install -q numpy >> build.log 2>&1 || stop numpy build.log
  log "built from $(git -C $ROOT rev-parse --short HEAD); files:$FILES"
}
# What an attacker wins from five of a plain file: the first lab's own rows, or played here with its seed, so that each is played once
five() {
  local s x f b=${LBR6:-$LAB/bin/lbr6}; [ -s $b ] || b=$X/lbr6
  for x in base $FILES; do for s in fcpa6 off6 trap6; do f=$C/plain/$s-$x.csv; [ -s $f ] && continue
    local file=$(path $x) old=$FIVE_ROWS/$s-$x-time.csv; [ $x = base ] && file=$BASE old=$FIVE_ROWS/$s-e0-time.csv
    if [ -z "${PRACTICE:-}" ] && [ $READING = 1 ] && [ -s $old ] && [ $(wc -l < $old) = $((FIVE + 1)) ]; then cp $old $f; log "plain/$s-$x.csv from the lab"; continue; fi
    step plain/$s-$x.csv $b --against "blueprint:$file?$R" --settings $s --play "blueprint:$PLAY?$R" --deals $FIVE --seed ${FIVE_SEED:-$([ $READING = 1 ] && echo 1318056 || echo $STRIKE)} --players 6 --threads $T --out $OUT/five.json --deal-rows {}
  done; done
}
# Somebody acts weak at five councils of V2's words: the notes for all strikes
notes() {
  step notes.txt $X/examples/warm --file "$F" --council "${W2/pays=P/pays=0.06}" --weak small:1 --tables 1316627 --seed $ACT --sessions $WARM --hands 5,10,20,40 --write $WARM --odds $C/odds.txt --threads $T --out {}
  [ -s $C/slots.txt ] || python3 $D/../room_safety/read.py choose $C/odds.txt $SLOTS > $C/slots.txt; log "$(wc -l < $C/slots.txt) sessions opened"
}
# What each way of paying is booked, and what it costs
payers() { for w in trap6 books:trap6:0.5 books:trap6:1; do local n=${w//:/_}; [ -s $C/payers/$n.csv ] && continue; mkdir -p $OUT/part
    $X/examples/planner --file "$F" --who $w --seed $PAY --sessions $PAYERS --hands 300 --threads $T --to $OUT/part > $C/payers/$n.log 2>&1 && mv $OUT/part/$n.csv $C/payers/$n.csv && log "payers/$n.csv" || stop $w $C/payers/$n.log; done; }
# Five councils with those notes, in each form, on every file. Low prices, so that every account covers the hand: here the price doesn't matter
strike() { # NAME WORDS ATTACKERS SLOTS
  local to=$C/strikes/$1; [ -s $to.done ] && return; $X/examples/strike --file "$F" --council "$2" $([ "$2" = plain ] || echo --notes $C/notes.txt --slots $C/slots.txt) --settings $3 --seed $STRIKE --deals $DEALS --count $4 --threads $T --to $to >> $C/strikes/$1.log 2>&1 && date -u > $to.done && log "strikes/$1" || stop "strikes $1" $C/strikes/$1.log; }
strikes() {
  local n=$(wc -l < $C/slots.txt) x f; strike plain plain fcpa6,off6,trap6 $n
  for x in $FILES; do strike S-$x "$(words S $x 0.01 0)" fcpa6,off6,trap6 $n; done
  for f in V T; do [[ " $FORMS " = *" $f "* ]] || continue; for x in $FILES; do strike $f-$x "$(words $f $x 0.01 0.06)" trap6 $n; strike $f-$x-o "$(words $f $x 0.01 0.06)" off6 $((n / 2)); done; done
}
prices() { python3 $D/read.py prices $C $FILES > $C/prices.part 2> $C/prices.log && mv $C/prices.part $C/prices.txt || stop prices $C/prices.log; cat $C/prices.txt | tee -a steps-$READING.txt; }
# The switch alone, in chips: each form with moves=off at its own prices, and the practised file in every hand
chips() {
  local x k f arms c P; for x in $FILES; do for k in $(kinds_of $x); do read -r letters place players <<< "$(table $k)"; arms=
    for f in $FORMS; do read -r c P <<< "$(price $x $f)"; [ -n "$c" ] && [ $c != none ] || { log "$x $f has no price"; continue; }
      [ $f = S ] && arms="$arms,$(sit "$(words S $x $c 0)" $letters)" || arms="$arms,$(sit "$(words $f $x $c $P '&moves=off')" $letters)"; done
    step chips/$k-$x.csv room --arms "${arms#,}${arms:+,}file=$(path $x)" --table $k --tables $players --seed $((CHIPS + place)) --sessions $SWITCH --price 0 --out {}; done; done
}
# The council's changes, priced from the home of each hand. V2 and today's council once a kind, on the same cards
priced() {
  local x k f arms c P; for x in $FILES; do for k in $(kinds_of $x); do read -r letters place players <<< "$(table $k)"; arms=
    step priced/$k-base.csv room --arms "$(sit "${W2/pays=P/pays=0.19}" $letters),$(sit "${W0/pays=P/pays=0.06}" $letters)" --table $k --tables $players --seed $((COST + place)) --sessions $PRICED --price 60 --out {}
    for f in T V; do [[ " $FORMS " = *" $f "* ]] || continue; read -r c P <<< "$(price $x $f)"; [ -n "$c" ] && [ $c != none ] && arms="$arms,$(sit "$(words $f $x $c $P)" $letters)"; done
    [ -z "$arms" ] || step priced/$k-$x.csv room --arms "${arms#,}" --table $k --tables $players --seed $((COST + place)) --sessions $PRICED --price 60 --out {}; done; done
}
# One of ours among strong players, and a stranger among five of ours: how often the second file plays there, and what it costs
strong() {
  local x f c P w arms s="$STRANGERS"; [ -n "$s" ] || { log "no strangers here"; return; }; local one=${s%%;*}
  for x in $FILES; do arms=; for f in $FORMS; do read -r c P <<< "$(price $x $f)"; [ -n "$c" ] && [ $c != none ] || continue
      [ $f = S ] && w=$(words S $x $c 0) || w=$(words $f $x $c $P '&moves=off'); arms="$arms,$w"
      step strong/ours-base.csv $X/examples/room --file "$one&$R&map=1" --threads $T --table files --five "$F" --tables 0 --seed $((HARD + 1)) --sessions $((STRONG / 2)) --price 0 --out {}
      step strong/ours-$x-$f.csv $X/examples/room --file "$one&$R&map=1" --threads $T --table files --five "council:$F&$w" --tables 0 --seed $((HARD + 1)) --sessions $((STRONG / 2)) --price 0 --out {}; done
    [ -n "$arms" ] || continue; arms="${arms#,},file=$(path $x)"
    step strong/strangers-$x.csv room --arms "$arms" --table files --five "$(echo "$s" | sed "s/;/\&$R\&map=1;/g")&$R&map=1" --tables 0 --seed $HARD --sessions $STRONG --price 0 --out {}
    step strong/copies-$x.csv room --arms "$arms" --table files --five "$F" --tables 0 --seed $((HARD + 1)) --sessions $STRONG --price 0 --out {}
    step strong/mixed-$x.csv room --arms "$arms" --table files --five "$one&$R&map=1;$F;$one&$R&map=1;$F;$one&$R&map=1" --tables 0 --seed $((HARD + 1)) --sessions $STRONG --price 0 --out {}; done
}
# One council alone with weak players and a faker: the practised file plays most hands there, and only one account pays
lone() {
  local x f c P; for x in $FILES; do for f in $FORMS; do read -r c P <<< "$(price $x $f)"; [ -n "$c" ] && [ $c != none ] || continue
    step lone/$f-$x.csv $X/examples/lone --file "$F" --council "$(words $f $x 0.01 0.06)" --kind formula --tables 1316627 --seed $LONE --strikes $LONE --sessions ${LONELY:-8} --deals 600 --threads $T --out {}; done; done
}
read_all() { python3 $D/read.py all $C | tee reading-$READING.txt; }
all() { build; five; notes; payers; strikes; prices; chips; priced; read_all; }
second() { [ $READING = 2 ] && [ -n "${CANDIDATE:-}" ] || stop "second: say READING=2 and CANDIDATE=FORM:LEVEL" /dev/null; all; strong; read_all; }
[ $# -gt 0 ] || set -- all
for s in "$@"; do [ "$s" = read ] && s=read_all; declare -F $s > /dev/null || stop "no step $s" /dev/null; $s; done
log "$* ended"
