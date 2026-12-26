#!/bin/bash
# The steps of plan.json and attackers.json: what search wins more than its plain file, priced at the forks (README.md). It plays with the other pages' programs as they are:
# engine/crates/exam/examples/forks.rs counts, docs/research/runs/exam/thinker/read.py reads. The same command goes on after a stop: a piece that is there isn't played again.
#   build                 the program
#   play TABLE:NUMBERS..  so many table numbers of HANDS hands at each table: second, stranger, b, copies, formula, amateur, learned, fcpa6, wide-t, and lone-second and so on
#   read                  the page
# FILE and CARDS: the plain file. SEARCH: the searcher's name without its file (engine/crates/search/src/over.rs). WHOLE_FROM: a hand with a smaller pot at the flop, in big blinds, is looked at more rarely and counts more.
# SMALL: at most so many numbers a table (for the try here). SHARE=3/10: only the third of ten machines' pieces (free.sh); PIECE, the numbers a piece, must then be the same on all of them.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); mkdir -p "$OUT/rows"; cd "$OUT"
FORKS=${FORKS:-$OUT/target/release/examples/forks}; READ=never-all-in+near-all-in; T=${T:-$(nproc)}
PLAIN="blueprint:${FILE:?}?tables=${CARDS:?}&read=$READ&map=1"
say() { echo "$(date -u +%T) $*" | tee -a steps.txt; }
build() { [ -x "$FORKS" ] || (cd "$ROOT/engine" && CARGO_TARGET_DIR="$OUT/target" cargo build --release --locked -p exam --example forks) 2> build.log; say built; }

seat() { # who sits there, in the program's words
  case $1 in
    lone-*) echo "lone:$(file "${1#lone-}")" ;;
    formula | amateur | learned | fcpa6 | wide-t) echo "$1" ;;
    *) echo "strong:$(file "$1")" ;;
  esac
}
file() { case $1 in copies) echo same ;; b) echo "${BOT:?}" ;; *) local f="$1_FILE" c="$1_CARDS"; echo "blueprint:${!f}?tables=${!c}&read=$READ&map=1" ;; esac; }
# Every table has a seed of its own, so no two play the same cards.
seed() { local i=0 t; for t in second stranger b copies formula amateur learned fcpa6 wide-t lone-second lone-stranger lone-b lone-copies speed; do [ "$t" = "$1" ] && { echo $((SEED + i)); return; }; i=$((i + 1)); done; exit 1; }
piece() { # table, first number, how many
  local out="rows/$1-$2.jsonl" pairs=${PAIRS:-1000}; [ -s "$out" ] && return
  case $1 in fcpa6 | wide-t) pairs=${ATTACKERS_PAIRS:-100} ;; esac
  "$FORKS" --plain "$PLAIN" --arms "$SEARCH@$PLAIN" --table "$(seat "$1")" --players "$PLAYERS" --seed "$(seed "$1")" \
    --first "$2" --count "$3" --hands "$HANDS" --pairs "$pairs" --ways own,all --whole-from "$WHOLE_FROM" --threads "$T" > "$out.part" 2> "rows/$1-$2.log" || { tail -3 "rows/$1-$2.log" >&2; exit 1; }
  mv "$out.part" "$out"; say "$1: $3 numbers from $2"
}
play() { local at n first piece k share=${SHARE:-1/1}; for at in "$@"; do n=${at#*:}
  piece=${PIECE:-4096}; case $at in wide-t:*) piece=${WIDE_PIECE:-2048} ;; esac     # what a stop costs on the big machine: ten minutes, at wide-t half an hour (its few long hands leave cores idle at the end of a shorter piece)
  case $at in *b:*) [ -n "${BOT:-}" ] || { say "$at left out: the outside bot isn't here"; continue; } ;; esac
  [ -z "${SMALL:-}" ] || [ "$n" -le "$SMALL" ] || n=$SMALL
  for ((first = 0, k = 1; first < n; first += piece, k++)); do
    (((k - ${share%/*}) % ${share#*/} == 0)) || continue
    piece "${at%:*}" $first $((n - first < piece ? n - first : piece)); done; done; }
page() { local t; for t in second stranger b copies formula amateur learned fcpa6 wide-t lone-second lone-stranger lone-b lone-copies; do
    ls rows/"$t"-[0-9]*.jsonl > /dev/null 2>&1 || continue; echo "== $t"; python3 "$ROOT/docs/research/runs/exam/thinker/read.py" search rows/"$t"-[0-9]*.jsonl; done > page.txt.part; mv page.txt.part page.txt; say read; }
case ${1:?} in build) build ;; play) shift; play "$@" ;; read) page ;; *) echo "no step is called $1"; exit 1 ;; esac
