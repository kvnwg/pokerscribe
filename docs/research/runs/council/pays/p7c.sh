#!/bin/bash
# "Pays first": one council among four weak players (PLAN.md)
cd "$(dirname "$0")"; F="run200/strategy-16000000.bps?tables=k200&read=never-all-in+near-all-in&map=1"
for k in formula amateur learned; do
  ./p7/new/lone --file "$F" --council "salt=1&home=seat" --kind $k --tables 1316626 --seed 1317157 --strikes 1317158 --sessions 12 --deals 1000 --threads 4 --out p7/lone_$k.csv || exit 1
  date -u
done
