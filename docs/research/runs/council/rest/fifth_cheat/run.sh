#!/bin/bash
# run.sh STEP...: the steps of ../fifth_cheat.md on lab files, $0. The same command goes on after a stop. Needs env.sh (F: our file, H: the clever one's and the strangers', X: the programs, B and P: the two forms).
# five:FROM:TO sessions of strikes at five of ours. strangers:lean|ours:FROM:TO one of ours among four. weak:KIND:FROM:TO one of ours among weak players. evening:TABLE:FROM:TO whole evenings, nobody struck.
S=/tmp/claude-0/s/218286063982/scratchpad; cd $S/cheat; . ./env.sh; export F H X B P; D=${DEALS:-100}; say() { echo "$(date -u +%T) $*" >> steps.txt; }
strike() { # WHO WAY SESSION: one session, one thread
  local more=() words=$B to=strikes/$1-$2-$3; [ $2 != plans ] || words=$P; [ $1 != clever ] || more=(--his "$H" $([ $2 = plain ] || echo --his-notes notes/n.his))
  [ $2 = plain ] && more+=(--council plain) || more+=(--council "$words" --notes notes/n.txt --slots notes/n.slots)
  [ -s $to.done ] || { "$X/strike" --file "$F" "${more[@]}" --settings trap-all --seed 1321766 --deals ${DEALS:-100} --first $3 --count 1 --books 1 --threads 1 --to $to > $to.log 2>&1 && date -u > $to.done; }; }
export -f strike
for step in "$@"; do IFS=: read -r what a b c <<< "$step"; case $what in
five) for ((k = a; k < b; k++)); do for who in perfect clever; do for way in plain trim plans; do echo $who $way $k; done; done; done | xargs -P 4 -L 1 bash -c 'strike $0 $1 $2'; say "$step";;
strangers|weak) if [ $what = weak ]; then T=(--kind $a --tables 1316671 --seed 1321763 --strikes 1321764); elif [ $a = lean ]; then T=(--strangers "$H;$H;$H;$H" --seed 1321761 --strikes 1321762); else T=(--strangers "$F;$F;$F;$F" --seed 1321761 --strikes 1321762); fi
  f=strikes/$what-$a-$b; both=(--council "$B;$P" --names trim,plans --settings trap-all --deals $D --first $b --sessions $((c - b)) --books 1 --threads 4)
  [ -s $f-perfect-plans.csv ] || "$X/lone" --file "$F" "${T[@]}" "${both[@]}" --odds $f-perfect-WAY.odds --out $f-perfect-WAY.csv > $f-perfect.log 2>&1; say "$step perfect $?"
  [ -s $f-wild-plans.csv ] || "$X/lone" --file "$F" "${T[@]}" "${both[@]}" --how storms:100 --plain $f-perfect-trim.csv --odds $f-wild-WAY.odds --out $f-wild-WAY.csv > $f-wild.log 2>&1; say "$step wild $?"
  [ -s $f-clever-plans.csv ] || "$X/lone" --file "$F" "${T[@]}" "${both[@]}" --his "$H" --odds $f-clever-WAY.odds --out $f-clever-WAY.csv > $f-clever.log 2>&1; say "$step clever $?";;
evening) case $a in five) T=(--seed 1321767);; lean) T=(--beside strangers --strangers "$H;$H;$H;$H" --seed 1321769);; ours) T=(--beside strangers --strangers "$F;$F;$F;$F" --seed 1321769);; *) T=(--beside $a --tables 1316671 --seed 1321768);; esac
  for w in perfect clever; do to=evening/$a$([ $w = perfect ] || echo -his)/$b; more=(); [ $w = perfect ] || more=(--his "$H"); mkdir -p $to
  [ -s $to/done ] || { "$X/planner" --file "$F" --keeps '&pull=1:1:0.03' --who trap-all,books:trap-all:1 "${T[@]}" "${more[@]}" --first $b --sessions $((c - b)) --hands 300 --threads 4 --to $to > $to/log.txt 2>&1 && date -u > $to/done; }; say "$step $w $?"; done;;
esac; done
# The notes of five:, once before: warm --file "$F" --council "$B" --weak small:1 --tables 1316671 --seed 1321765 --sessions 40 --hands 5,10,20,40 --write 40 --odds notes/n.odds --out notes/n.txt --his "$H" --his-out notes/n.his
# and ../../bold/safety/read.py choose notes/n.odds 16 > notes/n.slots
