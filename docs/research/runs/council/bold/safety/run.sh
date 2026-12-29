#!/bin/bash
# The steps of README.md. The same command goes on after a stop. $0, offline.
#   FILE=mwi-1.bps TABLES=k60 OUT=folder BIN=target/release bash run.sh STEP...
# STEP: weak:HOW (somebody acts weak, `small:1`), strike:NOTES:WAY:ATTACKERS:SEED:DEALS:SESSIONS, plainfile:ATTACKERS:SEED:DEALS:SESSIONS, pay:SEED:SESSIONS, paybeside:SEED:SESSIONS,
#   FIRST=K: strikes from session K on. lone:WAY:ATTACKERS:DEALS:SESSIONS, live:NAME:ATTACKER:M:SEED:SESSIONS, livebeside:NAME:ATTACKER:M:SEED:SESSIONS. NAME: a line of forms.txt; WAY: a line of ways.txt.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; mkdir -p "${OUT:?}"/{notes,strikes,pay,lone,live}; cd "$OUT"; X="${BIN:?}/examples"
F="${FILE:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"; O='salt=1&home=seat'; KINDS=${KINDS:-formula amateur learned}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
way() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$D/ways.txt"; }
form() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$D/forms.txt"; }
for step in "$@"; do IFS=, read -r what a b c d e f <<< "$(tr : , <<< "$step" | sed 's/^\([^,]*\),/\1,/')"; case $what in
weak) how="${step#weak:}"; n=${how//:/}      # the notes don't hang on the account; `agreed` keeps them, as the others would
  [ -s notes/$n.txt ] || "$X/warm" --file "$F" --council "$O&pays=0.06&credit=900&agree=off&bluffs=agree" --weak "$how" --tables 1316671 --seed 1320361 --sessions 40 --hands 5,10,20,40 --write 40 --odds notes/$n.odds --threads $T --out notes/$n.part > notes/$n.log 2>&1 && mv -n notes/$n.part notes/$n.txt 2>/dev/null
  python3 "$D/read.py" choose notes/$n.odds 16 > notes/$n.slots; log "$step: $(wc -l < notes/$n.slots) sessions opened; $(tail -1 notes/$n.log)";;
strike) mkdir -p strikes/$d-$e
  "$X/strike" --file "$F" --council "$O&pays=0.06&credit=900$(way $b)" --notes notes/$a.txt --slots notes/$a.slots --settings "${c//+/,}" --seed $d --deals $e --first ${FIRST:-0} --count $f --books 1 --threads $T --to strikes/$d-$e/$a.$b >> strikes.log 2>&1; log "$step: $?";;
plainfile) mkdir -p strikes/$b-$c
  "$X/strike" --file "$F" --council plain --settings "${a//+/,}" --seed $b --deals $c --first ${FIRST:-0} --count $d --books 1 --threads $T --to strikes/$b-$c/plain >> strikes.log 2>&1; log "$step: $?";;
pay) mkdir -p pay/five; "$X/planner" --file "$F" --books 0 --who trap6,books:trap6:0.5,books:trap6:1 --seed $a --sessions $b --threads $T --to pay/five >> pay.log 2>&1; log "$step: $?";;
paybeside) for k in $KINDS; do mkdir -p pay/$k; "$X/planner" --file "$F" --books 0 --beside $k --tables 1316671 --who trap6,books:trap6:0.5,books:trap6:1 --seed $a --sessions $b --threads $T --to pay/$k >> pay.log 2>&1; log "$step $k: $?"; done;;
lone) for k in $KINDS; do [ -s lone/$a-$k.csv ] || "$X/lone" --file "$F" --council "$O&pays=0.06&credit=900$(way $a)" --kind $k --tables 1316671 --seed 1320368 --strikes 1320369 --settings "${b//+/,}" --deals $c --sessions $d --threads $T --out lone/$a-$k.csv >> lone.log 2>&1; log "$step $k: $?"; done;;
live|livebeside) for k in $([ $what = live ] && echo five || echo $KINDS); do mkdir -p live/$a/$k
  more=(); [ $what = live ] || more=(--beside $k --tables 1316671)
  if [ "$a" = file ]; then who=(--books 0 --who "${b//+/,}"); else who=(--council "$(form "$a")" --who "plans:$b:$c"); fi
  [ -n "$(ls live/$a/$k 2>/dev/null)" ] || "$X/planner" --file "$F" "${who[@]}" "${more[@]}" --seed $d --sessions $e --threads $T --to live/$a/$k >> live.log 2>&1; log "$step $k: $?"; done;;
*) log "$step: no such step";;
esac; done
