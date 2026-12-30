#!/bin/bash
# folds.sh BIN FILE CARDS OUT: step 1 of README.md, on 4 cores in minutes. The answers to a bet (examples/answers.rs) and the bits a decision (examples/bits.rs), with `draws=real` and without.
# TRY=1: a few tables of the seed for tries, never counted.
set -uo pipefail
B=${1:?}; F="${2:?}?tables=${3:?}&map=1"; O=${4:?}; mkdir -p "$O/bits-old" "$O/bits-real"
TABLES=120 FROM=2000 HANDS=300 SESSIONS=40 SEED=1321464; [ "${TRY:-0}" = 1 ] && TABLES=4 FROM=9000 HANDS=60 SESSIONS=4 SEED=1321498
for t in formula amateur learned folk; do people=1316671; [ $t = folk ] && people=1317859
  [ -s "$O/answers-$t.csv" ] || { "$B/answers" $t $people $FROM $TABLES $HANDS > "$O/part" && mv "$O/part" "$O/answers-$t.csv" || exit 1; }
  for d in old real; do [ -s "$O/bits-$d/$t.done" ] || { "$B/bits" --file "$F" --maker $t --tables $people --seed $SEED --sessions $SESSIONS --at 0,30,100,300 --draws $d --out "$O/bits-$d" > "$O/bits-$d/$t.txt" 2>&1 && echo done > "$O/bits-$d/$t.done" || { tail -3 "$O/bits-$d/$t.txt"; exit 1; }; }; done
  echo "$(date -u +%T) $t"
done
