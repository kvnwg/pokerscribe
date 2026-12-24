#!/bin/bash
# "Pays first", bar 2: p7b.sh acts|fakers|strikes (PLAN.md)
cd "$(dirname "$0")"; mkdir -p p7/strikes
B=run200/strategy-16000000.bps; O="tables=k200&read=never-all-in+near-all-in&map=1"; F="$B?$O"; P="blueprint:$B?read=never-all-in+near-all-in"
OLD="salt=1&home=seat"; NEW="$OLD&pays=0.06&credit=7.5"; ASKED="$OLD&pays=0.06&shared=off"; T="--tables 1316624 --threads 4"
one() { # name first-deal against
  ./search lbr6 --settings fcpa6 --against "$3" --play "$P" --tables k200 --deals 600 --first-deal $2 --seed 1317155 --threads 4 --block 2 \
    --out p7/strikes/$1.json --deal-rows p7/strikes/$1.csv > p7/strikes/$1.log 2>&1 || { echo "$1 failed"; tail -n 3 p7/strikes/$1.log; exit 1; }
}
case $1 in
  acts)
    ./p7/gifts --file "$F" --who "limps:1,station,formula,amateur,learned" $T --seed 1317150 --sessions 300 --hands 100 --out p7/acts_gave.csv || exit 1
    for w in limps:1=5,10,20,50,100 station=3,5,10 formula=10,25,50 amateur=10,25,50 learned=10,25,50; do n=${w%%=*}; k=${n/:/}
      ./p7/warm --file "$F" --council "$NEW" --weak $n $T --seed 1317150 --sessions 300 --hands ${w#*=} --write 8 --out p7/notes_$k.txt --odds p7/odds_$k.txt --chips p7/chips_$k.txt || exit 1
    done;;
  fakers)
    ./p7/faker --file "$F" --council "$NEW" --how limps:1 --fill 1 $T --seed 1317154 --sessions 40 --out p7/faker_never.csv || exit 1
    ./p7/faker --file "$F" --council "$NEW" --how station --fill 300 $T --seed 1317154 --sessions 40 --out p7/faker_atonce.csv || exit 1
    ./p7/faker --file "$F" --council "$ASKED" --how station --fill 300 $T --seed 1317154 --sessions 40 --out p7/faker_atonce_asked.csv;;
  strikes) # p7b.sh strikes WHO:HANDS ... : the plain file, then each of them, 8 sessions
    [ -n "$SESSIONS" ] && while [ ! -e p7/gut/done ]; do sleep 2; done # the blind reading goes first
    shift; for s in 0 1 2 3 4 5 6 7; do [ -f p7/strikes/plain_$s.csv ] || one plain_$s $((s*600)) "$P"; done
    for w in $*; do k=${w%%:*}; h=${w#*:}; for s in ${SESSIONS:-0 1 2 3 4 5 6 7}; do
      c="council:$F&$OLD&frozen=p7/bare/notes_$k.txt@$s@$h"; [ -f p7/strikes/${k}_${s}_$h.csv ] || one ${k}_${s}_$h $((s*600)) "$c,$c,$c,$c,$c"
    done; echo "$w"; date -u; done;;
  wise)
    W="./p7/new/faker --wise 1 --file $F $T --seed 1317156"
    $W --council "$NEW" --how limps:1 --fill 1 --sessions 80 --out p7/wise_never.csv || exit 1
    $W --council "$NEW" --how station --fill 300 --sessions 40 --out p7/wise_atonce.csv || exit 1
    $W --council "$ASKED" --how station --fill 300 --sessions 40 --out p7/wise_atonce_asked.csv;;
  alone) # one council, four plain files
    for s in 0 1 2 3 4 5 6 7; do c="council:$F&$OLD&frozen=p7/bare/notes_limps1.txt@$s@5"; one alone_${s}_5 $((s*600)) "$c,$P,$P,$P,$P"; done;;
esac
date -u
