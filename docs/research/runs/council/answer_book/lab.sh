#!/usr/bin/env bash
# The answer book's lab (README.md). $0, 4 cores, 15 GB. One line does all of it and goes on after a stop; a training that was cut off starts again.
#   W=/root/answer bash lab.sh all        train, plain, council, plan, attack
# $W/bin holds practise, room, lbr6 and abstraction-build of main 8bbd7b145, room with seeds.patch; $W/k20 and $W/k20s the card groups with their settings (setup).
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); W=${W:-/root/answer}; T=4; O=$W/rows; mkdir -p "$O" "$W/files"
R="read=never-all-in+near-all-in+tiny-first&map=1"
# `next`'s council, its words to the letter but for the mend, which these files don't have; PLAN is its planning
NEXT="notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off"
PLAN="ahead=12:2&trust=10:0.2"
# TABLE:people:the council's kinds without the players' own maker:the books that never met them:cards of b), cards of c)
TABLES="formula:1316699:TDR:TD:1322811:1322821 amateur:1316699:GTD:TD:1322812:1322822 learned:1316699:GR:GR:1322813:1322823 folk:1317841+1317849+1317859:GTDR:GR:1322814:1322824 gut:1316655:GTDR:GTDR:1322815:1322825"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
stop() { log "STOPPED: $*"; exit 1; }
step() { # OUT PROGRAM...: OUT is written by the program itself, under another name until it is whole
  local out=$O/$1; shift; [ ! -s "$out" ] || return 0
  "$@" "$O/one.part" > "$O/one.txt" 2>&1 && mv "$O/one.part" "$out" || stop "$(basename "$out"): $(tail -c 300 "$O/one.txt")"; }

setup() { local n s
  for n in k20:1 k20s:1317628; do s=${n#*:}; n=${n%:*}; [ -s "$W/$n/done" ] || { "$W/bin/abstraction-build" build --buckets 20 --seed "$s" --threads $T --out "$W/$n" > "$W/$n.txt" 2>&1 && cat "$W/$n"/{flop,turn,river}.abs | sha256sum | cut -c1-16 > "$W/$n/done"; } || stop "cards $n"
    echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$W/$n\",\"training\":{\"seed\":1,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$W/$n.json"; done; }
train() { # NAME CARDS SEED KINDS CHANCE ROUNDS-EXPECTED SECONDS. The rounds only set the discounts
  [ ! -s "$W/files/$1.txt" ] || return 0
  "$W/bin/practise" "$W/$2.json" "$3" "$4" "$5" "$6" 0 "$7" "$W/files/$1" > "$W/files/$1.part" 2> "$W/files/$1.err" && mv "$W/files/$1.part" "$W/files/$1.txt" || stop "training $1: $(tail -c 300 "$W/files/$1.err")"
  rm -f "$W/files/$1-time.marks"; log "trained $1: $(cut -c1-300 "$W/files/$1.txt")"; }
trainings() {
  train base k20 1322801 GTDR 0 14500000 1200
  train GR5 k20 1322802 GR 0.5 9000000 1200;   train GR9 k20 1322803 GR 0.9 8000000 1200
  train TD5 k20 1322804 TD 0.5 9000000 1200;   train TD9 k20 1322805 TD 0.9 8000000 1200
  train GTDR5 k20 1322806 GTDR 0.5 9500000 1200; train GTDR9 k20 1322807 GTDR 0.9 8500000 1200
  train S k20s 1322808 GTDR 0 8000000 660; }     # the attackers' own file: a stranger with other card groups
file() { echo "$W/files/$1-time.bps?tables=$W/k20&$R"; }
room() { # OUT FILE ARM TABLE PEOPLE CARDS FIRST SESSIONS PRICE
  step "$1" "$W/bin/room" --file "$(file "$2")" --arms "$3" --table "$4" --tables "$5" --seed "$6" --first "$7" --sessions "$8" --hands 300 --price "$9" --threads $T --out; }
each() { # WHAT SESSIONS BLOCK BOOK...: the council on the base and on the books' files at every table, block by block. The folk's three crowds share the sessions
  local what=$1 n=$2 block=$3 t k people kinds book b c cards at x p i all; shift 3
  for ((at = 0; at < n; at += block)); do for t in $TABLES; do IFS=: read -r k people kinds book b c <<< "$t"
    IFS=+ read -ra all <<< "$people"; i=$(((at / block) % ${#all[@]})); p=${all[$i]}
    [ "$what" = council ] && cards=$b x="kinds=$kinds&$NEXT" || cards=$c x="kinds=$kinds&$NEXT&$PLAN"
    for f in base "$@"; do [ "$f" = base ] || f=$book$f; room "$what-$k-$f-$(printf %05d "$at").csv" "$f" "$x" "$k" "$p" "$cards" "$at" "$block" 60; done; done; log "$what: $((at + block)) of $n sessions a table"; done; }
plain() { local t k people kinds book b c p i all
  for t in $TABLES; do IFS=: read -r k people kinds book b c <<< "$t"; IFS=+ read -ra all <<< "$people"
    for ((i = 0; i < 3; i++)); do p=${all[$((i % ${#all[@]}))]}; room "plain-$k-$(printf %05d $((i * 8000))).csv" base "file=$W/files/${book}5-time.bps,file=$W/files/${book}9-time.bps" "$k" "$p" "$b" $((i * 8000)) 8000 0; done; log "plain at $k"; done; }
attack() { local s x
  for x in base GR5 GR9 TD5 TD9 GTDR5 GTDR9; do for s in fcpa6 trap6; do
    step "$s-$x.csv" "$W/bin/lbr6" --against "blueprint:$W/files/$x-time.bps?read=never-all-in+near-all-in+tiny-first" --settings $s --play "blueprint:$W/files/S-time.bps?read=never-all-in+near-all-in" --deals 100000 --seed 1322831 --players 6 --threads $T --out "$O/$s-$x.json" --deal-rows; done; log "attackers at $x"; done; }
all() {
  trainings; plain; each council 1000 100 5 9
  python3 "$D/read.py" "$O" b > "$W/b.txt" || stop "b) can't be read"; log "b) is whole: $(tail -n 1 "$W/b.txt")"
  P=$(sed -n 's/^GO ON WITH p = 0\.//p' "$W/b.txt"); if [ -n "$P" ]; then each plan 100 20 "$P"; python3 "$D/read.py" "$O" c "$P" > "$W/c.txt" || stop "c) can't be read"; log "c) is whole: $(tail -n 1 "$W/c.txt")"; fi
  attack; python3 "$D/read.py" "$O" attack > "$W/attack.txt" || stop "the attackers can't be read"; log "ALL WHOLE"; }
"$@"
