#!/bin/bash
# "Pays first": p7.sh weak|strangers|gifts|warm|strikes|fakers (PLAN.md)
cd "$(dirname "$0")"; mkdir -p p7
O="tables=k200&read=never-all-in+near-all-in&map=1"; F="run200/strategy-16000000.bps?$O"; NEW="salt=1&home=seat&pays=0.06&credit=7.5"; ASKED="salt=1&home=seat&pays=0.06&shared=off"
STR="file:runkb10/strategy-6000000.bps?tables=kb10&read=never-all-in+near-all-in&map=1"
go() { ./p7/lab --file "$F" --arms "salt=1&home=seat,$NEW,$ASKED" --table "$2" --tables 1316623 --seed $3 --sessions $4 --hands 300 --price 60 --threads 4 --out p7/$1.csv > p7/$1.log 2>&1 && tail -n 11 p7/$1.log || { echo "$1 failed"; tail -3 p7/$1.log; exit 1; }; date -u; }
case $1 in
  weak) go formula formula 1317129 300; go amateur amateur 1317130 300; go learned learned 1317148 300;;
  strangers) go strangers "$STR" 1317149 200;;
esac
