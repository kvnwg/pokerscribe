#!/bin/bash
# The job of PLAN.md, step by step: bash again.sh STEP. Every step goes on after a stop and never plays again what is there.
#   build    the match program and the one that makes card tables
#   cards    the 1,000 / 550 / 200 card groups of four-flopturn, over the 200 that are there, each file held against its sha256
#   check    the yardstick is the old one: practice hands of 26 December (../programs/d_practice.txt) on the full file; then a few practice hands of every row that needs no outside bot
#   play ROW [ROW ...]      counted hands (play.py)
#   read     the one reading (read.py), into reading.txt. It says nothing while a planned row is missing whole
# OUT, T: from the job. NAMES= a folder with four-flopturn and big-tree-small as NAME.bps and NAME.cards. BOT= the outside bot. PRACTICE=1: only practice seeds.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../../.." && pwd)
OUT=${OUT:?}; NAMES=${NAMES:?}; T=${T:-$(nproc)}; export OUT T; mkdir -p "$OUT"
W=${W:-$OUT/target/again}; mkdir -p "$W"      # beside the rows, never kept
BIN=${BIN:-$ROOT/engine/target/release}; export FORKS=$BIN/examples/forks PYTHONDONTWRITEBYTECODE=1
FT=${FLOPTURN:-$W/cards/k200-flopturn}
export FOUR="$NAMES/four-flopturn.bps?tables=$FT" BIG="$NAMES/big-tree-small.bps?tables=$NAMES/big-tree-small.cards"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }

case ${1:?a step} in
  build)
    cd "$ROOT/engine" && cargo build --release --locked -p exam --example forks && cargo build --release --locked -p abstraction --bin abstraction-build && say "built";;
  cards)
    [ -n "${FLOPTURN:-}" ] && { say "card tables: given"; exit 0; }
    mkdir -p "$W/cards/k200" && for x in flop turn river; do ln -sfn "$(readlink -f "$NAMES/big-tree-small.cards")/$x.abs" "$W/cards/k200/$x.abs"; done
    W=$W python3 - "$HERE" "$BIN" "$FT" <<'P' && say "card tables: right";;
import os, sys
sys.path.insert(0, sys.argv[1])
import bots
k = bots.kit()
k.card_tables(bots.settings(k), "k200-flopturn", sys.argv[3], sys.argv[2])
P
  check)
    P=$OUT/practice; mkdir -p "$P"; bad=
    if [ -z "${SMALL:-}" ]; then      # the full file alone gives the old digits
      N=4 OUT=$P/old T=$T BIG="blueprint:$NAMES/big-tree-small.bps?tables=$NAMES/big-tree-small.cards&read=never-all-in+near-all-in&map=1" bash "$HERE/../programs/d.sh" practice
      python3 "$HERE/read.py" --old "$P/old" | tee "$P/old.txt" || bad="$bad the old digits"
    fi
    for row in ours-among-yards yard-among-ours formula amateur learned; do      # one after the other: a row and its twin
      PRACTICE=1 COUNT=${COUNT:-$T} HANDS=${HANDS:-20} python3 "$HERE/play.py" "$row-files" "$row" || bad="$bad $row"
    done
    python3 "$HERE/read.py" --practice "$OUT" | tee "$P/practice.txt" || bad="$bad practice"
    [ -z "$bad" ] && say "CHECK PASSED" || { say "CHECK FAILED:$bad"; exit 1; };;
  play) shift; exec python3 "$HERE/play.py" "$@";;
  read) python3 "$HERE/read.py" "$OUT" > "$OUT/reading.part" && mv "$OUT/reading.part" "$OUT/reading.txt" && say "read" || { say "NOT READ: $(tail -n 1 "$OUT/reading.part")"; exit 1; };;
  *) echo "no step is called $1"; exit 1;;
esac
