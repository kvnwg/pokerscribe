#!/bin/bash
# Bar 2 again for the safer council with search on the river: p9.sh warm|strikes WHO:HANDS...|shut|wise (PLAN.md). Seeds and deals as in p7b.sh.
# Its programs (faker, warm, search) are those of commit e38382e0 on claude/council-9: main can't open a council with river=.
cd "$(dirname "$0")"; mkdir -p p9/strikes p9/bare
B=run200/strategy-16000000.bps; F="$B?tables=k200&read=never-all-in+near-all-in&map=1"; P="blueprint:$B?read=never-all-in+near-all-in"
OLD="salt=1&home=seat"; NEW="$OLD&pays=0.06&credit=7.5&river=0.2"; T="--tables 1316624 --threads 4"
one() { # name first-deal against
  [ -f p9/strikes/$1.csv ] || ./p9/search lbr6 --settings fcpa6 --against "$3" --play "$P" --tables k200 --deals 600 --first-deal $2 --seed 1317155 --threads 4 --block 2 \
    --out p9/strikes/$1.json --deal-rows p9/strikes/$1.csv > p9/strikes/$1.log 2>&1 || { echo "$1 failed"; tail -n 3 p9/strikes/$1.log; exit 1; }
}
case $1 in
  warm)
    for w in limps:1=5 amateur=10; do n=${w%%=*}; k=${n/:/}
      ./p9/warm --file "$F" --council "$NEW" --weak $n $T --seed 1317150 --sessions 300 --hands ${w#*=} --write 8 --out p9/notes_$k.txt --odds p9/odds_$k.txt --chips p9/chips_$k.txt || exit 1
      cut -d' ' -f1-538 p9/notes_$k.txt > p9/bare/notes_$k.txt # a council without an account takes notes without one
    done;;
  strikes) shift; for w in $*; do k=${w%%:*}; h=${w#*:}; for s in 0 1 2 3 4 5 6 7; do
      c="council:$F&$OLD&river=0.2&frozen=p9/bare/notes_$k.txt@$s@$h"; one ${k}_${s}_$h $((s*600)) "$c,$c,$c,$c,$c"
    done; echo "$w"; date -u; done;;
  shut) for s in 0 1 2 3 4 5 6 7; do one shut_$s $((s*600)) "council:$F&kinds=none&notes=off&gate=off&$OLD&river=0.2"; done;;
  wise) ./p9/faker --wise 1 --file "$F" $T --seed 1317156 --council "$NEW" --how limps:1 --fill 1 --sessions 80 --out p9/wise_never.csv || exit 1;;
esac
date -u
