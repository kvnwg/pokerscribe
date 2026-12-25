#!/bin/bash
# Two files, the one reading of PLAN.md. $0, offline, 4 cores. One command a machine:
#
#   ME=M4 bash two_files.sh all        builds, plays today's bot, waits for the prices, plays the rest, packs the rows
#
# The same command goes on after a stop: a step whose rows are there is left alone. ME says which files and which sessions are this machine's (`part` below), so no two machines share a hand.
# Nobody looks at a figure before everything is played, `gut` included. The packed rows (OUT/rows-ME.tar.gz) are to be pushed to the machine's own branch.
#
# The steps one by one, `bash two_files.sh STEP [STEP ...]`:
#   build      the programs
#   early      what needs no price: today's bot at this machine's tables, among strong strangers and in the exam's seating
#   main       waits for prices.txt of the page's branch, then every other arm on the same cards
#   lone       line e                 own        our own copies                    share      packs the rows
#   books payers notes strikes prices            the attackers' side, from which the prices follow (played once, on the machine `main`)
#   struck     five open councils of this machine's candidates, attacked (line c, at the end)
#   read       what the rows of all machines say: FOLDERS="..." (each an unpacked rows-ME.tar.gz)
#
# Where (the first lab's places, if nothing is said, or the second lab's if only its folder ~/next-tree-lab is there):
#   LAB=/root/weak-lab     its folder. Then BASE=$LAB/pilot/e0-time.bps TABLES=$LAB/k20 STRANGERS="$LAB/S-time.bps?tables=$LAB/k20s" PRACTISED=$LAB/pilot/%-time.bps
#   LAB=~/next-tree-lab    the second lab: BASE=$LAB/files/mwi-2.bps TABLES=$LAB/tables/k60 (or MWI=... K60=..., as for its own script), PRACTISED=$LAB/two/files/%-time.bps, and its
#                          strangers: two of ours and BOT, the outside bot's file. In PRACTISED % is the file's name: gr10 or td20
#   OUT=/root/two-files    where everything goes: OUT/rows, small text
# How much: TABLE sessions of 300 hands in a block (20). FILES, HONEST, RELATED, STRONG, EXAM: other files or blocks than `part` says.
# For the strikes: BOOKS deals (4000), PAYERS sessions (60), LONE deals (12000), SLOTS sessions for trap6 and half as many for off6 (8).
# GATE=0.99: the surer gate for the second file. PRACTICE=1: practice cards.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); T=${T:-4} ME=${ME:-main}
LAB=${LAB:-$([ ! -d /root/weak-lab ] && [ -d $HOME/next-tree-lab ] && echo $HOME/next-tree-lab || echo /root/weak-lab)}
R="read=never-all-in+near-all-in"
if [ -d "$LAB/two/files" ]; then      # the second lab
  BASE=${BASE:-${MWI:-$LAB/files/mwi-2.bps}} TABLES=${TABLES:-${K60:-$LAB/tables/k60}} PRACTISED=${PRACTISED:-$LAB/two/files/%-time.bps}
  if [ -z "${STRANGERS+x}" ]; then STRANGERS=; for x in third-1 lean-1; do [ ! -s $LAB/files/$x.bps ] || STRANGERS="$STRANGERS${STRANGERS:+;}$LAB/files/$x.bps?tables=$LAB/tables/k60s"; done; fi
  [ -n "${BOT+x}" ] || [ ! -s $LAB/b/B-small.plcp ] || BOT="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"
fi
OUT=${OUT:-/root/two-files} GATE=${GATE:-}
BASE=${BASE:-$LAB/pilot/e0-time.bps} TABLES=${TABLES:-$LAB/k20} PRACTISED=${PRACTISED:-$LAB/pilot/%-time.bps} STRANGERS=${STRANGERS-$LAB/S-time.bps?tables=$LAB/k20s} BOT=${BOT:-}
TABLE=${TABLE:-20} BOOKS=${BOOKS:-4000} PAYERS=${PAYERS:-60} LONE=${LONE:-12000} WARM=${WARM:-40} SLOTS=${SLOTS:-8} DEALS=${DEALS:-300}
X=$OUT/target/release/examples; C=$OUT/rows$GATE; mkdir -p $C/{books,strikes,payers,tables,strong,lone}; cd $OUT
# Seeds (docs/research/seeds.json, council-two-files). The exam's seating has three of its own.
if [ -n "${PRACTICE:-}" ]; then ACT=1318691 STRIKE=1318692 PAY=1318693 HAND=1318694 HARD=1318699 ALONE=1318700 SEAT=1318694 OWN=1318691 WEAK=1316627 FOLK=1317849
else ACT=1318651 STRIKE=1318652 PAY=1318653 HAND=1318679 HARD=1318684 ALONE=1318685 SEAT=1318686 OWN=1318669 WEAK=1316628 FOLK=1317856; fi

# This machine's part: its files, and its blocks at their honest tables, the related ones, among strangers and in the exam's seating
part() { case $1 in
  kgx9z) echo "gr10 td20|20 21|20 21 22||";;
  M4)    echo "gr10|0 1 2 3||0 1 2 3 4 5|";;
  M5)    echo "gr10|4 5 6|||0 1 2 3";;
  M2)    echo "td20|10 11 12 13||10 11 12 13 14 15|";;
  M1)    echo "td20|14 15 16|||10 11 12 13";;
  *)     echo "||||";; esac; }
IFS='|' read -r files honest related strong exam <<< "$(part $ME)"
FILES=${FILES:-$files} HONEST=${HONEST:-$honest} RELATED=${RELATED:-$related} STRONG=${STRONG:-$strong} EXAM=${EXAM:-$exam}

log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
# step NAME COMMAND...: writes rows/NAME, with {} for it in the command
step() { local f=$C/$1 a=() x from=$SECONDS; shift; [ -s "$f" ] && return; for x in "$@"; do a+=("${x//\{\}/$f.part}"); done
  "${a[@]}" > $f.log 2>&1 && mv $f.part $f && log "${f#$C/} ($((SECONDS - from)) s)" || stop "${f#$C/}" $f.log; }
path() { echo "${PRACTISED//%/$1}"; }
F="$BASE?tables=$TABLES&$R&map=1"; O='salt=1&home=seat'
# words FORM P: a council without a second file. T: today's words. V: the next council's. second FILE c: what is added
words() { [ $1 = T ] && echo "$O&pays=$2&credit=7.5" || echo "$O&pays=$2&credit=5&agree=off&bluffs=agree"; }
second() { echo "&second=$(path $1)&second-pays=$2${GATE:+&second-gate=$GATE}"; }
price() { awk -v n=$1 -v f=$2 '$1 == n && $2 == f { print $3, $4 }' $C/prices.txt; }
# The kinds of table a file has never met the makers of
honest() { [[ $1 = gr* ]] && echo learned folk gut || echo formula amateur gut; }
has() { [[ " $1 " = *" $2 "* ]]; }
# kind: the council's models that don't know the makers of its players, its place among the seeds, its players
table() { case $1 in formula) echo TDR 0 $WEAK;; amateur) echo GTD 1 $WEAK;; learned) echo GR 2 $WEAK;; folk) echo - 3 $FOLK;; gut) echo - 4 $WEAK;; esac; }
sit() { [ $2 = - ] && echo "$1" || echo "${1%%home=seat*}home=seat&kinds=$2${1#*home=seat}"; }

build() {
  (cd $ROOT/engine && CARGO_TARGET_DIR=$OUT/target CARGO_INCREMENTAL=0 cargo build --release -p council --example room --example warm --example strike --example planner --example lone) > build.log 2>&1 || stop build build.log
  python3 -c 'import numpy' 2>/dev/null || pip install -q numpy >> build.log 2>&1 || stop numpy build.log
  log "$ME: built from $(git -C $ROOT rev-parse --short HEAD); files: $FILES"
}

# The attackers' side. What an attacker is booked a hand at five of a plain file, by our accounts. What it wins comes from the lab's own 100,000 deals (attacked.txt)
books() { local x five from; for x in base $FILES; do [ -s $C/books/${x}_trap6_0.books ] && continue; five=() from=$SECONDS; [ $x = base ] || five=(--five "$(path $x)")
    $X/strike --file "$F" "${five[@]}" --books 1 --settings fcpa6,off6,trap6 --seed $STRIKE --deals $BOOKS --count 1 --threads $T --to $C/books/$x > $C/books/$x.log 2>&1 && log "books/$x ($((SECONDS - from)) s)" || stop "books $x" $C/books/$x.log
  done; }
# The three ways of paying: what each is booked and gives up, against councils that never open
payers() { local w n; for w in trap6 books:trap6:0.5 books:trap6:1; do n=${w//:/_}; [ -s $C/payers/$n.csv ] && continue; mkdir -p part
    $X/planner --file "$F" --who $w --seed $PAY --sessions $PAYERS --hands 300 --threads $T --to part > $C/payers/$n.log 2>&1 && mv part/$n.csv $C/payers/$n.csv && log "payers/$n.csv" || stop $w $C/payers/$n.log; done; }
# Somebody acts weak at five councils (that know this second file; base: that know none): their notes for the strikes, and what acting weak costs. All of them sit with the same cards
note() { local x=$1 more=; [ $x = base ] || more=$(second $x 0.05)
  step strikes/notes-$x.txt $X/warm --file "$F" --council "$(words V 0.06)$more" --weak small:1 --tables 1316627 --seed $ACT --sessions $WARM --hands 5,10,20,40 --write $WARM --odds $C/strikes/odds-$x.txt --chips $C/strikes/chips-$x.txt --threads $T --out {}
  [ -s $C/strikes/slots-$x.txt ] || python3 $D/../room_safety/read.py choose $C/strikes/odds-$x.txt 16 > $C/strikes/slots-$x.txt; log "$x: $(wc -l < $C/strikes/slots-$x.txt) sessions opened"; }
strike() { local to=$C/strikes/$1 from=$SECONDS; shift; $X/strike --file "$F" --books 1 --seed $STRIKE --deals $DEALS --threads $T --to $to "$@" >> $to.log 2>&1 && log "strikes/$(basename $to) ($((SECONDS - from)) s)" || stop "$to" $to.log; }
# Five open councils of a form, without a second file (today's bot T-base and the next council V-base) or with one. Low prices, so that every account covers
attack() { local f=$1 x=$2 s n more=; [ $x = base ] || more=$(second $x 0.01); n=$(head -$SLOTS $C/strikes/slots-$x.txt | wc -l); for s in trap6:$n off6:$(((n + 1) / 2)); do
    strike $f-$x --council "$(words $f 0.06)$more" --notes $C/strikes/notes-$x.txt --slots $C/strikes/slots-$x.txt --settings ${s%:*} --count ${s#*:}; done; }
plain() { strike plain --council plain --settings trap6 --count $SLOTS; strike plain --council plain --settings off6 --count $(((SLOTS + 1) / 2)); }
notes() { note base; }
strikes() { plain; attack T base; attack V base; }
struck() { local x; plain; for x in $FILES; do note $x; attack T $x; attack V $x; done; }
prices() { python3 $D/read.py prices $C $FILES > $C/prices.part 2> $C/prices.log && mv $C/prices.part $C/prices.txt || stop prices $C/prices.log; tee -a steps.txt < $C/prices.txt; }

# sat NAME WORDS MODELS BLOCK OPTIONS...: one arm at one table, priced, a block of sessions. NAME holds its prices, so a new price plays anew
sat() { local name=$1 arm=$(sit "$2" $3) b=$4; shift 4; step $name.b$b.csv $X/room --file "$F" --threads $T --arms "$arm" "$@" --first $((b * TABLE)) --sessions $TABLE --price 60 --out {}; }
at_table() { local k=$1 b=$2 l place players; read -r l place players <<< "$(table $k)"; sat tables/$k.$3 "$4" $l $b --table $k --tables $players --seed $((HAND + place)); }
at_exam() { local k=$1 b=$2 l place players; read -r l place players <<< "$(table $k)"; sat tables/exam-$k.$3 "$4" - $b --table $k --tables $players --seed $((SEAT + place)); }
# Strong strangers: of a file's six blocks the first four against five of the outside bot, the last two against strangers of our own making
at_strong() { local who=ours five; five=$(full); [ -z "$BOT" ] || [ ${2: -1} -gt 3 ] || who=outside five=$BOT
  sat strong/$who.$3 "$4" - $2 --table files --tables 0 --seed $HARD --five "$five"; }
full() { local x; for x in ${STRANGERS//;/ }; do case $x in plcp:*|*read=*) echo "$x";; *) echo "$x&$R&map=1";; esac; done | paste -sd ';'; }
# seats COMMAND: every table and block of this machine: COMMAND PLACE KIND BLOCK FILES, the files that play there. The blocks go round, so that a stop leaves whole ones
seats() { local b k x on; for b in $(echo $HONEST $RELATED | xargs -n1 | sort -nu); do for k in formula amateur learned folk gut; do on=
      for x in $FILES; do if has "$(honest $x)" $k; then has "$HONEST" $b && on="$on $x"; else has "$RELATED" $b && on="$on $x"; fi; done; [ -z "$on" ] || $1 at_table $k $b $on; done; done
  [ -z "$STRANGERS" ] || for b in $STRONG; do $1 at_strong - $b $FILES; done
  for b in $EXAM; do for k in formula amateur learned; do $1 at_exam $k $b $FILES; done; done; }
now() { $1 $2 $3 today "$(words T 0.06)"; }
rest() { local at=$1 k=$2 b=$3 x f c P; shift 3; read -r c P <<< "$(price base V)"; [ $at != at_table ] || $at $k $b V-$P "$(words V $P)"
  for x in "$@"; do for f in T V; do read -r c P <<< "$(price $x $f)"; $at $k $b $f-$x-$c-$P "$(words $f $P)$(second $x $c)"; done; done; }
early() { seats now; }
main() { [ -s $C/prices.txt ] || log "waits for the prices"
  until [ -s $C/prices.txt ]; do git -C $ROOT fetch -q origin claude/better-reading-1 2>/dev/null && git -C $ROOT show FETCH_HEAD:docs/research/runs/council/two_files/prices.txt > $C/prices.new 2>/dev/null && [ -s $C/prices.new ] && mv $C/prices.new $C/prices.txt || sleep 60; done
  grep -q none $C/prices.txt && stop "a price is missing" $C/prices.txt; log "prices: $(grep -v '#' $C/prices.txt | paste -sd ';')"; seats rest; }
# One plain second file alone with four weak players and an attacker, against our own file in its seat
lone() { local x; for x in $FILES; do step lone/$x.csv $X/lone --file "$F" --one "$(path $x)" --kind formula --tables 1316627 --seed $ALONE --strikes $ALONE --sessions 8 --deals $((LONE / 8)) --settings fcpa6,off6,trap6 --threads $T --out {}; done; }
# Two of ours and four weak players: do our copies stay "maybe one of us"?
own() { local x; for x in $FILES; do step strong/own-$x.txt $X/warm --file "$F" --council "$(words V 0.20)$(second $x 0.05)" --weak formula --councils 2 --tables 1316627 --seed $OWN --sessions 40 --hands 300 --write 0 --threads $T --odds {} --out own.txt; done; }
share() { tar czf rows$GATE-$ME.tar.gz -C $C --exclude='*.log' --exclude='*.part' --exclude='notes-*' . && log "to be pushed: $OUT/rows$GATE-$ME.tar.gz"; }
all() { for x in $FILES; do [ -s "$(path $x)" ] || stop "no $(path $x)" /dev/null; done; build; early; main; share; }
reading() { python3 $D/read.py reading ${FOLDERS:-$C} | tee reading.txt; }
[ $# -gt 0 ] || { sed -n 2,32p "$0"; exit; }
for s in "$@"; do [ $s = read ] && s=reading; declare -F $s > /dev/null || stop "no step $s" /dev/null; $s; done
log "$ME: $* ended"
