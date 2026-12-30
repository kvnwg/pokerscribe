#!/bin/bash
# The proof of README.md, "One set of notes, many books": the whole bot on a plain file and on shelves, every move, every chance and every digit of the notes. $0.
#   L=folder of train.sh BIN=target/release OUT=folder bash shelf.sh one|two|three
# one: a shelf with o100 alone against o100, at 100 blinds and with every seat's own stack. two: a shelf with o50 and o100 against o50 at 50 blinds and against o100
# at 100. three: a shelf with o50, o100 and o200 against each of them at its depth, and then with every seat's own stack; needs 5 GB of free memory.
# BIN/examples/shelf_look is engine/crates/search/examples/shelf_look.rs. Practice cards, which never count.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; . "$D/names.sh"; mkdir -p "$OUT"
COUNCIL=$(whole x | sed 's/^[^|]*map=1&//; s/|.*//') # its words after those of the file
shelf() { local f; for f in "${@:2}"; do plain "$f"; done > "$OUT/$1.shelf"; echo "both:council:shelf:$OUT/$1.shelf?$COUNCIL|over:$THINK@shelf:$OUT/$1.shelf"; }
look() { local out="$OUT/$1.txt"; shift; "$BIN/examples/shelf_look" "$@" > "$out.part" 2>&1 && mv "$out.part" "$out"; } # name, stacks, sessions, hands, seed, threads, names
case ${1:-} in
  one)   S=$(shelf one o100)
         look one-at-100 100 2 150 1320777 1 "$(whole o100)" "$S"
         look one-drawn drawn:50,100,200 2 100 1320779 1 "$(whole o100)" "$S";;
  two)   S=$(shelf two o50 o100)
         look two-at-50 50 1 150 1320777 1 "$(whole o50)" "$S"
         look two-at-100 100 1 150 1320778 1 "$(whole o100)" "$S";;
  three) S=$(shelf three o50 o100 o200)
         look three-at-200 200 1 100 1320777 1 "$(whole o200)" "$S"
         look three-at-50 50 1 100 1320778 1 "$(whole o50)" "$S"
         look three-drawn drawn:20,35,50,70,85,95,100,100,100,105,115,130,160,200,250 2 150 1320779 1 "$S";;
esac
