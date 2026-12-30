#!/bin/bash
# run.sh: the strikes of ../planning_cheat.md, only the new form, on the cards of ../fifth_cheat/run.sh, whose folder and env.sh it uses. The same command goes on after a stop.
S=/tmp/claude-0/s/218286063982/scratchpad; cd $S/cheat; . ./env.sh; A="$B&ahead=12:2"; export F H X A; say() { echo "$(date -u +%T) ahead $*" >> steps.txt; }
for b in 0 4 8; do for t in lean ours; do f=strikes/strangers-$t-$b; w=$H; [ $t = lean ] || w=$F
  for who in perfect wild clever; do more=(); [ $who = wild ] && more=(--how storms:100 --plain $f-perfect-trim.csv); [ $who = clever ] && more=(--his "$H")
    [ -s $f-$who-ahead.csv ] || "$X/lone" --file "$F" --strangers "$w;$w;$w;$w" --seed 1321761 --strikes 1321762 --council "$A" --names ahead --settings trap-all --deals 100 --first $b --sessions 4 --books 1 --threads 4 \
      "${more[@]}" --odds $f-$who-WAY.odds --out $f-$who-WAY.csv > $f-$who-ahead.log 2>&1; say "$t $b $who $?"; done; done; done
strike() { local more=() to=strikes/$1-ahead-$2; [ $1 != clever ] || more=(--his "$H" --his-notes notes/n.his)
  [ -s $to.done ] || { "$X/strike" --file "$F" "${more[@]}" --council "$A" --notes notes/n.txt --slots notes/n.slots --settings trap-all --seed 1321766 --deals 100 --first $2 --count 1 --books 1 --threads 1 --to $to > $to.log 2>&1 && date -u > $to.done; }; }
export -f strike; for k in 0 1 2 3 4 5 6 7; do for who in perfect clever; do echo $who $k; done; done | xargs -P 4 -L 1 bash -c 'strike $0 $1'; say "five"; say "end"
