#!/bin/bash
# The tables of README.md, anew: for each crowd 18 times ten earlier evenings of 300 hands, and a table of each ten (line K of tables/CROWD.txt is pack K's, line 18 is for practice).
#   CHAIR=... CARDS=... bash docs/research/runs/council/crowd/teach.sh [WORK] [EVENINGS AT ONCE]
# In our chair sits the small known file `other` as it is, without a council (CHAIR, sha256 c6b5b8c682fc57dd1550cd9119ddf3fc95cde37bfeaac6141751d6f6f732432b, with its cards k40o): the tables are about the other
# five, and so a gigabyte of memory is enough. The teachers are tuning people, never judging ones, and their sessions are no other run's. Half an hour of one core for all five crowds; needs numpy.
set -uo pipefail
cd "$(dirname "$0")" && J=$PWD && cd "$(git rev-parse --show-toplevel)" || exit 1
W=${1:-$HOME/crowd-teach}; mkdir -p "$W"
: "${CHAIR:?the file other in its small form}" "${CARDS:?the folder with its cards}"
[ "$(sha256sum "$CHAIR" | cut -d ' ' -f 1)" = c6b5b8c682fc57dd1550cd9119ddf3fc95cde37bfeaac6141751d6f6f732432b ] || { echo "another file sat in the chair"; exit 1; }
(cd engine && cargo build -q --release -p council --example lesson) || exit 1
BIN=${CARGO_TARGET_DIR:-$PWD/engine/target}/release/examples/lesson
FILE="$CHAIR?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1"
card=1323421
for crowd in formula amateur learned folk gut; do
  people=1316697; [ $crowd = folk ] && people=1317856
  "$BIN" --file "$FILE" --table $crowd --tables $people --seed $card --first 500000 --sessions 180 --hands 300 --threads "${2:-4}" --out "$W/$crowd.rows" || exit 1
  python3 tools/council/crowd/learn.py "$W/$crowd.rows" "$J/tables/$crowd.txt" 10 || exit 1
  rm "$W/$crowd.rows"      # up to half a gigabyte a crowd, made again in minutes
  card=$((card + 1))
done
