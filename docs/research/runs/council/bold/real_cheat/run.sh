#!/bin/bash
# The steps of README.md, $0, offline. The same command goes on after a stop.
#   FILE=ours.bps TABLES=its-groups HIS=his.bps HIS_TABLES=his-groups OUT=folder BIN=target/release bash run.sh STEP...
# STEP: notes (note: only small:1; note:fitted: the same for the fitted council, which `fitted` and `trim` need), plain[:SESSIONS], strikes:WAY:FROM:TO (sessions, both cheats), gives6:FROM:TO, near, pay:SESSIONS,
#   lone:WAY+WAY...:KIND:FROM:TO (one of ours beside weak players, trap-all; the first way's rows from our plain file serve the others), evening:five|KIND:FROM:TO (whole sessions hand by hand: what he wins and is booked, how sure we are of him)
# ONLY=his: without the perfect cheat, where his rows are there already.
# TAG=far: another file of his (HIS, HIS_TABLES), whose rows stand beside those of the first one. OUT is the one of ../safety/run.sh: the perfect cheat's trap6 and the notes come from there.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); S="$D/../safety"; mkdir -p "${OUT:?}"/{notes,strikes/1320363-300,strikes/1320363-300-his}; cd "$OUT"; export TAG=${TAG:-his}; mkdir -p strikes/1320363-300-$TAG; X="${BIN:?}/examples"
W='read=never-all-in+near-all-in&map=1'; F="${FILE:?}?tables=${TABLES:?}&$W"; H="${HIS:?}?tables=${HIS_TABLES:?}&$W"; O='salt=1&home=seat&pays=0.06&credit=900'
if [ -n "${PRACTICE:-}" ]; then s=(1320411 1320412 1320413 1320414 1320412 1320413); else s=(1320361 1320363 1320364 1320365 1320368 1320369); fi; export STRIKES=${s[1]} DEALS=${DEALS:-300}      # PRACTICE=1: the practice seeds. DEALS: fewer for a try
CHEATS="his ours"; [ "${ONLY:-}" != his ] || CHEATS=his; KEEPS='&pull=1:1:0.03'
log() { echo "$(date -u +%FT%TZ) $*" | tee -a cheat-steps.txt; }
way() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$S/ways.txt"; }
export X F H O
# WHOSE(ours|his) NOTES WAY WORDS ATTACKERS SESSION: one session of strikes on one thread
one() { local to=strikes/1320363-300 more=(); [ $1 = ours ] || { to=$to-$TAG; more=(--his "$H" --his-notes notes/$2.$TAG); }
  "$X/strike" --file "$F" --council "$O$4" --notes notes/$2.txt --slots notes/$2.slots --settings $5 --seed $STRIKES --deals $DEALS --first $6 --count 1 --books 1 --threads 1 "${more[@]}" --to $to/$2.$3 >> cheat.log 2>&1
  echo "$(date -u +%FT%TZ) $1 $2.$3 $5 $6: $?" >> cheat-steps.txt; }
export -f one
many() { xargs -P 4 -d '\n' -n 1 bash -c 'IFS="|" read -r a b c d e f <<< "$0"; one "$a" "$b" "$c" "$d" "$e" "$f"'; }
both() { # NOTES WAY FROM TO: his trap-all and trap6, and the perfect trap-all; the perfect trap6 if it isn't there
  for ((k = $3; k < $4; k++)); do for w in $CHEATS; do echo "$w|$1|$2|$(way $2)|trap-all,trap6|$k"; done; done | many; }
weak() { # NAME HOW WORDS: the notes of ours, and those that he works out
  [ -s notes/$1.$TAG ] || { "$X/warm" --file "$F" --council "$O$3" --weak $2 --tables 1316671 --seed ${s[0]} --sessions 40 --hands 5,10,20,40 --write 40 --odds notes/$1.odds2 --threads 4 --out notes/$1.txt2 --his "$H" --his-out notes/$1.part > notes/$1.$TAG.log 2>&1 && mv notes/$1.part notes/$1.$TAG; log "his notes $1: $?"
    if [ -s notes/$1.txt ]; then cmp notes/$1.txt notes/$1.txt2 && rm notes/$1.txt2 notes/$1.odds2 && log "$1: the same table as before"
    else mv notes/$1.txt2 notes/$1.txt; mv notes/$1.odds2 notes/$1.odds; python3 "$S/read.py" choose notes/$1.odds 16 > notes/$1.slots; log "$1: $(wc -l < notes/$1.slots) sessions opened"; fi; }; }
for step in "$@"; do IFS=: read -r what a b c d <<< "$step"; case $what in
note) [ -n "${a:-}" ] && weak small1f small:1 "$(way fitted)" || weak small1 small:1 "$(way agreed)";;
notes) weak small1 small:1 "$(way agreed)"; weak small1f small:1 "$(way fitted)"; weak gives6 gives:6 "$(way agreed)";;
plain) for w in $CHEATS; do to=strikes/1320363-300; more=(); [ $w = ours ] || { to=$to-$TAG; more=(--his "$H"); }
  "$X/strike" --file "$F" --council plain "${more[@]}" --settings trap-all,trap6$([ -n "${ONLY:-}" ] || echo ,fcpa6) --seed $STRIKES --deals $DEALS --first ${b:-0} --count ${a:-16} --books 1 --threads 4 --to $to/plain >> cheat.log 2>&1; log "$step, $w: $?"; done;;
strikes) case $a in fitted|trim) both small1f $a $b $c;; *) both small1 $a $b $c;; esac; log "$step ended";;
gives6) both gives6 agreed $a $b; log "$step ended";;
near) "$X/nearness" --file "$F" --his "$H" --seed 1320371 --sessions 400 --threads 4 > near-$TAG.txt 2>> cheat.log; log "near: $?";;
pay) for w in $CHEATS; do h=; more=(); [ $w = ours ] || { h=-$TAG; more=(--his "$H"); }; mkdir -p pay/five$h; to=pay/five$h
  for who in trap6 books:trap6:0.5 books:trap6:1 $([ $w = ours ] || echo "plays:$H"); do case $who in plays:*) f=plays;; *) f=${who//:/_};; esac
    ls $to/$f*.csv > /dev/null 2>&1 || "$X/planner" --file "$F" --books 0 --who "$who" "${more[@]}" --seed ${s[2]} --sessions $a --threads 4 --to $to >> cheat.log 2>&1; log "$step five$h $f: $?"; done; done;;
lone) for w in $CHEATS; do h=; more=(); [ $w = ours ] || { h=-$TAG; more=(--his "$H"); }; mkdir -p lone$h; first=
  for v in ${a//+/ }; do f=lone$h/$v-$b-$c.csv; again=(); [ -z "$first" ] || again=(--plain $first)
    [ -s $f ] || "$X/lone" --file "$F" --council "$O$(way $v)" --kind $b --tables 1316671 --seed ${s[4]} --strikes ${s[5]} --settings trap-all --deals $DEALS --first $c --sessions $((d - c)) --books 1 --odds ${f%.csv}.odds "${more[@]}" "${again[@]}" --threads 4 --out $f >> cheat.log 2>&1
    log "$step $v, $w: $?"; [ -n "$first" ] || first=$f; done; done;;
evening) for w in $CHEATS; do h=; more=(); [ $w = ours ] || { h=-$TAG; more=(--his "$H"); }
  if [ $a = five ]; then seed=${s[2]} who=trap-all,books:trap-all:1,trap6,books:trap6:1; else seed=${s[3]} who=trap-all,books:trap-all:1; more+=(--beside $a --tables 1316671); fi
  to=evening/$a$h/$b; mkdir -p $to; [ -s $to/done ] || "$X/planner" --file "$F" --keeps "$KEEPS" --who $who "${more[@]}" --seed $seed --first $b --sessions $((c - b)) --hands $DEALS --threads 4 --to $to >> cheat.log 2>&1 && touch $to/done; log "$step, $w: $?"; done;;
*) log "$step: no such step";;
esac; done
