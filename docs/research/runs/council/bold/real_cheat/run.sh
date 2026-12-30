#!/bin/bash
# The steps of README.md, $0, offline. The same command goes on after a stop.
#   FILE=ours.bps TABLES=its-groups HIS=his.bps HIS_TABLES=his-groups OUT=folder BIN=target/release bash run.sh STEP...
# STEP: notes (note: only small:1; note:fitted: the same for the fitted council, which `fitted` and `trim` need), plain[:SESSIONS], strikes:WAY:FROM:TO (sessions, both cheats), gives6:FROM:TO, near, pay:SESSIONS, paybeside:SESSIONS, lone:WAY:SESSIONS, open:SESSIONS
# TAG=far: another file of his (HIS, HIS_TABLES), whose rows stand beside those of the first one. OUT is the one of ../safety/run.sh: the perfect cheat's trap6 and the notes come from there.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); S="$D/../safety"; mkdir -p "${OUT:?}"/{notes,strikes/1320363-300,strikes/1320363-300-his,pay/five,pay/five-his,lone,lone-his}; cd "$OUT"; export TAG=${TAG:-his}; mkdir -p strikes/1320363-300-$TAG; X="${BIN:?}/examples"
W='read=never-all-in+near-all-in&map=1'; F="${FILE:?}?tables=${TABLES:?}&$W"; H="${HIS:?}?tables=${HIS_TABLES:?}&$W"; O='salt=1&home=seat&pays=0.06&credit=900'
log() { echo "$(date -u +%FT%TZ) $*" | tee -a cheat-steps.txt; }
way() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$S/ways.txt"; }
export X F H O
# WHOSE(ours|his) NOTES WAY WORDS ATTACKERS SESSION: one session of strikes on one thread
one() { local to=strikes/1320363-300 more=(); [ $1 = ours ] || { to=$to-$TAG; more=(--his "$H" --his-notes notes/$2.$TAG); }
  "$X/strike" --file "$F" --council "$O$4" --notes notes/$2.txt --slots notes/$2.slots --settings $5 --seed 1320363 --deals 300 --first $6 --count 1 --books 1 --threads 1 "${more[@]}" --to $to/$2.$3 >> cheat.log 2>&1
  echo "$(date -u +%FT%TZ) $1 $2.$3 $5 $6: $?" >> cheat-steps.txt; }
export -f one
many() { xargs -P 4 -d '\n' -n 1 bash -c 'IFS="|" read -r a b c d e f <<< "$0"; one "$a" "$b" "$c" "$d" "$e" "$f"'; }
both() { # NOTES WAY FROM TO: his trap-all and trap6, and the perfect trap-all; the perfect trap6 if it isn't there
  for ((k = $3; k < $4; k++)); do echo "his|$1|$2|$(way $2)|trap-all,trap6|$k"; echo "ours|$1|$2|$(way $2)|trap-all,trap6|$k"; done | many; }
weak() { # NAME HOW WORDS: the notes of ours, and those that he works out
  [ -s notes/$1.$TAG ] || { "$X/warm" --file "$F" --council "$O$3" --weak $2 --tables 1316671 --seed 1320361 --sessions 40 --hands 5,10,20,40 --write 40 --odds notes/$1.odds2 --threads 4 --out notes/$1.txt2 --his "$H" --his-out notes/$1.part > notes/$1.$TAG.log 2>&1 && mv notes/$1.part notes/$1.$TAG; log "his notes $1: $?"
    if [ -s notes/$1.txt ]; then cmp notes/$1.txt notes/$1.txt2 && rm notes/$1.txt2 notes/$1.odds2 && log "$1: the same table as before"
    else mv notes/$1.txt2 notes/$1.txt; mv notes/$1.odds2 notes/$1.odds; python3 "$S/read.py" choose notes/$1.odds 16 > notes/$1.slots; log "$1: $(wc -l < notes/$1.slots) sessions opened"; fi; }; }
for step in "$@"; do IFS=: read -r what a b c <<< "$step"; case $what in
note) [ -n "${a:-}" ] && weak small1f small:1 "$(way fitted)" || weak small1 small:1 "$(way agreed)";;
notes) weak small1 small:1 "$(way agreed)"; weak small1f small:1 "$(way fitted)"; weak gives6 gives:6 "$(way agreed)";;
plain) "$X/strike" --file "$F" --council plain --settings trap-all,trap6,fcpa6 --seed 1320363 --deals 300 --count ${a:-16} --books 1 --threads 4 --to strikes/1320363-300/plain >> cheat.log 2>&1; log "plain: $?"
  "$X/strike" --file "$F" --council plain --his "$H" --settings trap-all,trap6,fcpa6 --seed 1320363 --deals 300 --count ${a:-16} --books 1 --threads 4 --to strikes/1320363-300-$TAG/plain >> cheat.log 2>&1; log "plain, his: $?";;
strikes) case $a in fitted|trim) both small1f $a $b $c;; *) both small1 $a $b $c;; esac; log "$step ended";;
gives6) both gives6 agreed $a $b; log "$step ended";;
near) "$X/nearness" --file "$F" --his "$H" --seed 1320371 --sessions 400 --threads 4 > near-$TAG.txt 2>> cheat.log; log "near: $?";;
pay|paybeside) for k in $([ $what = pay ] && echo five || echo formula amateur learned); do more=(); [ $what = pay ] || more=(--beside $k --tables 1316671); seed=$([ $what = pay ] && echo 1320364 || echo 1320365)
  mkdir -p pay/$k pay/$k-his; who=trap6,books:trap6:0.5,books:trap6:1
  for h in "" -his; do [ -z "$h" ] || who="plays:$H,$who"; [ -s pay/$k$h/books_trap6_1.csv ] || "$X/planner" --file "$F" --books 0 --who $who "${more[@]}" $([ -z "$h" ] || printf -- '--his\n%s' "$H") --seed $seed --sessions $a --threads 4 --to pay/$k$h >> cheat.log 2>&1; log "$step $k$h: $?"; done; done;;
lone) for k in formula amateur learned; do for h in "" -his; do f=lone$h/$a-$k.csv; more=(); [ -z "$h" ] || more=(--his "$H")
  [ -s $f ] || "$X/lone" --file "$F" --council "$O$(way $a)" --kind $k --tables 1316671 --seed 1320368 --strikes 1320369 --settings trap-all,trap6 --deals 300 --sessions $b "${more[@]}" --threads 4 --out $f >> cheat.log 2>&1; log "$step $k$h: $?"; done; done;;
open) mkdir -p open/ours open/his; [ -s open/ours/books_trap6_1.csv ] || "$X/planner" --file "$F" --who trap6,books:trap6:0.5,books:trap6:1 --seed 1320364 --sessions $a --threads 4 --to open/ours >> cheat.log 2>&1; log "$step, ours: $?"
  [ -s open/his/small_1.csv ] || "$X/planner" --file "$F" --his "$H" --who "plays:$H,trap6,books:trap6:0.5,books:trap6:1,small:1" --seed 1320364 --sessions $a --threads 4 --to open/his >> cheat.log 2>&1; log "$step, his: $?";;
*) log "$step: no such step";;
esac; done
