#!/bin/bash
# Two files, all steps of PLAN.md in one script. $0, offline, 4 cores. The same command goes on after a stop: a step whose rows are there is left alone.
#
#   bash two_files.sh STEP [STEP ...]
#
#   build      the programs                            books      what attackers are booked at five of a plain file
#   payers     what each way of paying is booked        notes strikes      five open councils, attacked       prices     what follows from these four
#   today      today's bot at the tables (needs no price)       tables     every candidate, at its prices
#   without    the next council without a second file  strangers  among strong strangers       lone       line e        own        our own copies
#   exam       the exam's own seating                   read       what the rows say
#   share      packs this machine's rows into the page's folder, to be pushed (ME=its name)              take       unpacks the others' rows
#
# Which: FILES="gr10 td20 ..." (usually every one that is there), CANDIDATES="T:gr10 V:td20" (a form and a file; usually both forms of every file).
# Where (the first lab's places, if nothing is said):
#   LAB=/root/weak-lab     its folder. Then BASE=$LAB/pilot/e0-time.bps TABLES=$LAB/k20 STRANGERS="$LAB/S-time.bps?tables=$LAB/k20s"
#   PRACTISED=$LAB/pilot/%-time.bps      the practised files, % is the name: td10 gr10 td20 ...
#   ATTACKS=$LAB/pilot     the folder with fcpa6-%-time.csv, off6-... and trap6-... of the base and the files, as `lab.sh attack` writes them
#   OUT=/root/two-files    where the rows go: OUT/rows/READING, small text, to be pushed
# How much: BLOCKS="0 1 2" of TABLE sessions of 300 hands (40) at each weak table, STRONG="0 1 2" the same among strangers, BOOKS deals (4000), PAYERS sessions (120), LONE deals (12000).
# GATE=0.99: the surer gate for the second file. PRACTICE=1: practice cards.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); T=${T:-4}
LAB=${LAB:-/root/weak-lab} OUT=${OUT:-/root/two-files} READING=${READING:-1} GATE=${GATE:-}
BASE=${BASE:-$LAB/pilot/e0-time.bps} TABLES=${TABLES:-$LAB/k20} PRACTISED=${PRACTISED:-$LAB/pilot/%-time.bps} ATTACKS=${ATTACKS:-$LAB/pilot}
STRANGERS=${STRANGERS-$LAB/S-time.bps?tables=$LAB/k20s} BASE_NAME=${BASE_NAME:-e0}
TABLE=${TABLE:-40} BLOCKS=${BLOCKS:-0} STRONG=${STRONG:-0 1 2} BOOKS=${BOOKS:-4000} PAYERS=${PAYERS:-120} LONE=${LONE:-12000} WARM=${WARM:-40} SLOTS=${SLOTS:-16} DEALS=${DEALS:-300}
R="read=never-all-in+near-all-in"; X=$OUT/target/release/examples; C=$OUT/rows/$READING$GATE; mkdir -p $C/{books,strikes,payers,tables,strong,lone}; cd $OUT
# Seeds (docs/research/seeds.json, council-two-files). The exam's seating has three of its own.
if [ -n "${PRACTICE:-}" ]; then ACT=1318691 STRIKE=1318692 PAY=1318693 HAND=1318694 HARD=1318699 ALONE=1318700 SEAT=1318694 WEAK=1316627 FOLK=1317849
elif [ $READING = 1 ]; then ACT=1318651 STRIKE=1318652 PAY=1318653 HAND=1318658 HARD=1318662 ALONE=1318665 SEAT=1318666 WEAK=1316633 FOLK=1317854
else ACT=1318671 STRIKE=1318672 PAY=1318673 HAND=1318679 HARD=1318684 ALONE=1318685 SEAT=1318686 WEAK=1316628 FOLK=1317856; fi

log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps-$READING.txt; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
# step NAME COMMAND...: writes rows/READING/NAME, with {} for it in the command
step() { local f=$C/$1 a=() x from=$SECONDS; shift; [ -s "$f" ] && return; for x in "$@"; do a+=("${x//\{\}/$f.part}"); done
  "${a[@]}" > $f.log 2>&1 && mv $f.part $f && log "${f#$C/} ($((SECONDS - from)) s)" || stop "${f#$C/}" $f.log; }
path() { echo "${PRACTISED//%/$1}"; }
F="$BASE?tables=$TABLES&$R&map=1"; O='salt=1&home=seat'
if [ -n "${CANDIDATES:-}" ]; then FILES=$(for x in $CANDIDATES; do echo ${x#*:}; done | sort -u); fi
if [ -z "${FILES:-}" ]; then FILES=; for p in 10 20 40; do for m in gr td; do [ -s "$(path $m$p)" ] && FILES="$FILES $m$p"; done; done; fi
CANDIDATES=${CANDIDATES:-$(for x in $FILES; do echo T:$x V:$x; done)}
# words FORM P: a council without a second file. T: today's words. V: the next council's. second FILE c: what is added
words() { [ $1 = T ] && echo "$O&pays=$2&credit=7.5" || echo "$O&pays=$2&credit=5&agree=off&bluffs=agree"; }
second() { echo "&second=$(path $1)&second-pays=$2${GATE:+&second-gate=$GATE}"; }
price() { awk -v n=$1 -v f=$2 '$1 == n && $2 == f { print $3, $4 }' $C/prices.txt; }
# The honest open tables of a file, or every kind in the second reading; and gut only there
kinds_of() { if [ $READING = 2 ]; then echo formula amateur learned folk gut; elif [[ $1 = gr* ]]; then echo learned folk; else echo formula amateur; fi; }
# kind: the council's models that don't know the makers of its players, its place among the seeds, its players
table() { case $1 in formula) echo TDR 0 $WEAK;; amateur) echo GTD 1 $WEAK;; learned) echo GR 2 $WEAK;; folk) echo - 3 $FOLK;; gut) echo - 4 $WEAK;; esac; }
sit() { [ $2 = - ] && echo "$1" || echo "${1%%home=seat*}home=seat&kinds=$2${1#*home=seat}"; }
room() { $X/room --file "$F" --threads $T "$@"; }

build() {
  (cd $ROOT/engine && CARGO_TARGET_DIR=$OUT/target CARGO_INCREMENTAL=0 cargo build --release -p council --example room --example warm --example strike --example planner --example lone) > build.log 2>&1 || stop build build.log
  python3 -c 'import numpy' 2>/dev/null || pip install -q numpy >> build.log 2>&1 || stop numpy build.log
  log "built from $(git -C $ROOT rev-parse --short HEAD); files:" $FILES
}
# What an attacker is booked a hand at five of a plain file, by our accounts. What it wins comes from the lab's own 100,000 deals
books() { local x five from; for x in base $FILES; do [ -s $C/books/${x}_trap6_0.books ] && continue; five=() from=$SECONDS; [ $x = base ] || five=(--five "$(path $x)")
    $X/strike --file "$F" "${five[@]}" --books 1 --settings fcpa6,off6,trap6 --seed $STRIKE --deals $BOOKS --count 1 --threads $T --to $C/books/$x > $C/books/$x.log 2>&1 && log "books/$x ($((SECONDS - from)) s)" || stop "books $x" $C/books/$x.log
  done; }
# The three ways of paying: what each is booked and gives up, against councils that never open
payers() { local w n; for w in trap6 books:trap6:0.5 books:trap6:1; do n=${w//:/_}; [ -s $C/payers/$n.csv ] && continue; mkdir -p part
    $X/planner --file "$F" --who $w --seed $PAY --sessions $PAYERS --hands 300 --threads $T --to part > $C/payers/$n.log 2>&1 && mv part/$n.csv $C/payers/$n.csv && log "payers/$n.csv" || stop $w $C/payers/$n.log; done; }
# Somebody acts weak at five councils (that know this second file; base: that know none): their notes for the strikes. All of them sit with the same cards
notes() { local x more; for x in base $FILES; do more=; [ $x = base ] || more=$(second $x 0.05)
    step strikes/notes-$x.txt $X/warm --file "$F" --council "$(words V 0.06)$more" --weak small:1 --tables 1316627 --seed $ACT --sessions $WARM --hands 5,10,20,40 --write $WARM --odds $C/strikes/odds-$x.txt --threads $T --out {}
    [ -s $C/strikes/slots-$x.txt ] || python3 $D/../room_safety/read.py choose $C/strikes/odds-$x.txt $SLOTS > $C/strikes/slots-$x.txt; log "$x: $(wc -l < $C/strikes/slots-$x.txt) sessions opened"; done; }
# Five open councils in each form: without a second file (today's bot T-base and the next council V-base), and on every candidate's. Low prices, so that every account covers
strikes() { local cand x f s n more; strike plain --council plain --settings trap6 --count $SLOTS; strike plain --council plain --settings off6 --count $((SLOTS / 2))
  for cand in T:base V:base ${1-$CANDIDATES}; do x=${cand#*:} f=${cand%%:*} more=; [ $x = base ] || more=$(second $x 0.01); n=$(head -$SLOTS $C/strikes/slots-$x.txt | wc -l); for s in trap6:$n off6:$(((n + 1) / 2)); do
    strike $f-$x --council "$(words $f 0.06)$more" --notes $C/strikes/notes-$x.txt --slots $C/strikes/slots-$x.txt --settings ${s%:*} --count ${s#*:}; done; done; }
strike() { local to=$C/strikes/$1 from=$SECONDS; shift; $X/strike --file "$F" --books 1 --seed $STRIKE --deals $DEALS --threads $T --to $to "$@" >> $to.log 2>&1 && log "strikes/$(basename $to) ($((SECONDS - from)) s)" || stop "$to" $to.log; }
prices() { python3 $D/read.py prices $C $ATTACKS $BASE_NAME $FILES > $C/prices.part 2> $C/prices.log && mv $C/prices.part $C/prices.txt || stop prices $C/prices.log; tee -a steps-$READING.txt < $C/prices.txt; }
known() { [ -s $C/prices.txt ] || stop "no prices yet: first take the other machines' rows, then the step prices" /dev/null; }
# The rows of this machine for the others, and theirs from the page's folder. What is there already stays
share() { tar czf $D/rows-$READING$GATE-${ME:-$(hostname)}.tar.gz -C $C --exclude='*.log' --exclude='*.part' . && log "to be pushed: $D/rows-$READING$GATE-${ME:-$(hostname)}.tar.gz"; }
take() { local a; for a in $D/rows-$READING$GATE-*.tar.gz; do [ ! -s "$a" ] || { tar xzf $a -C $C --skip-old-files && log "taken: $(basename $a)"; }; done; }
# sat NAME WORDS MODELS OPTIONS...: one arm at one table, priced, in blocks of sessions. NAME holds its prices, so a new price plays anew
sat() { local name=$1 arm=$(sit "$2" $3) b; shift 3; for b in $BLOCKS; do step $name.b$b.csv room --arms "$arm" "$@" --first $((b * TABLE)) --sessions $TABLE --price 60 --out {}; done; }
at_table() { local k=$1 name=$2 l place players; read -r l place players <<< "$(table $k)"; sat tables/$k.$name "$3" $l --table $k --tables $players --seed $((HAND + place)); }
at_exam() { local k=$1 name=$2 l place players; read -r l place players <<< "$(table $k)"; sat tables/exam-$k.$name "$3" - --table $k --tables $players --seed $((SEAT + place)); }
at_strong() { sat strong/$1 "$2" - --table files --tables 0 --seed $HARD --five "$(echo "$STRANGERS" | sed "s/;/\&$R\&map=1;/g")&$R&map=1"; }
all_kinds() { local x; for x in $FILES; do kinds_of $x; done | sort -u; }
# arms COMMAND: every candidate's name, words and file, for the command
arms() { local cand x f c P; for cand in $CANDIDATES; do x=${cand#*:} f=${cand%%:*}; read -r c P <<< "$(price $x $f)"; [ -n "$c" ] && [ $c != none ] || { log "$x $f has no price"; continue; }
    $1 $x "$f-$x-$c-$P" "$(words $f $P)$(second $x $c)"; done; }
of_file() { local k; for k in $(kinds_of $1); do at_table $k "$2" "$3"; done; }
of_exam() { local k; for k in formula amateur learned; do at_exam $k "$2" "$3"; done; }
of_strong() { at_strong "$2" "$3"; }
# Today's bot at every table. It needs no price, so it can go first
today() { local k; for k in $(all_kinds); do at_table $k today "$(words T 0.06)"; done; [ -z "$STRANGERS" ] || BLOCKS="$STRONG" at_strong today "$(words T 0.06)"; }
tables() { known; arms of_file; }
# The next council without a second file, at the price that makes it as safe as today's bot
without() { local k c P; known; read -r c P <<< "$(price base V)"; for k in $(all_kinds); do at_table $k V-$P "$(words V $P)"; done; }
# One of ours among five strong strangers: how often the second file plays, what its hands lose, and how far the bot lies from today's in a session
strangers() { known; [ -n "$STRANGERS" ] && BLOCKS="$STRONG" arms of_strong || log "no strangers here"; }
# The exam's own seating: every kind of model sits. The three kinds of its weak tables
exam() { local k; known; for k in formula amateur learned; do at_exam $k today "$(words T 0.06)"; done; arms of_exam; }
# One plain second file alone with four weak players and an attacker, against our own file in its seat
lone() { local x; for x in $FILES; do step lone/$x.csv $X/lone --file "$F" --one "$(path $x)" --kind formula --tables 1316627 --seed $ALONE --strikes $ALONE --sessions 8 --deals $((LONE / 8)) --settings fcpa6,off6 --threads $T --out {}; done; }
# Two of ours and four weak players: do our copies stay "maybe one of us"?
own() { local x; for x in $FILES; do step strong/own-$x.txt $X/warm --file "$F" --council "$(words V 0.20)$(second $x 0.05)" --weak formula --councils 2 --tables 1316627 --seed $([ -n "${PRACTICE:-}" ] && echo 1318691 || echo 1318669) --sessions 40 --hands 300 --write 0 --threads $T --odds {} --out $OUT/own.txt; done; }
reading() { known; python3 $D/read.py $([ $READING = 1 ] && echo first || echo second) $C | tee reading-$READING.txt; }
[ $# -gt 0 ] || { sed -n 2,20p "$0"; exit; }
for s in "$@"; do [ $s = read ] && s=reading; declare -F $s > /dev/null || stop "no step $s" /dev/null; $s; done
log "$* ended"
