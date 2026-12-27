#!/bin/bash
# The big-raise patch of README.md, part 7: answers of our best file to raises much larger than its own. $0, offline.
#   OURS=.../strategy.bps TABLES=.../k200 X=engine/target/release/examples OUT=folder SEED=1319016 bash big.sh
# Another file: MENU (part 8 has the one for `five`); our own sizes are read in the file.
# 1. which flops such pots start with (LIST minutes of practice, seed LIST_SEED), 2. what those flops are worth when both play on by the file
# (seed SHARES_SEED), 3. the training (MINUTES, or ROUNDS if they are over first). A step whose file is there isn't done again. Leaves OUT/big-SEED.patch: a piece of our bot, it stays
# on the machine that made it. Several threads: the same seed gives nearly the same patch, not the same bits.
# SAME=1: the same bits on every machine that has the same file, so several machines can each make the patch and it needn't travel. List and training then run on one
# thread and stop after so many rounds (LIST_ROUNDS, ROUNDS), not after so many minutes. The last line's sha256 must be the same everywhere.
set -uo pipefail
OUT=${OUT:?}; X=${X:?}; T=${T:-$(nproc)}; SEED=${SEED:?}; mkdir -p "$OUT"; cd "$OUT" || exit 1
FILE="blueprint:${OURS:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"
# First raises to 4, 6 and 9 blinds (one more a limper), re-raises to 4.5 and 7 times, third raises to 4.5 times, all in. After the flop as the first patch.
MENU=${MENU:-"spec:pre_hu=4x+1l,6x+1l,9x+1l,a/4.5x,7x,a/4.5x,a/a pre_mw=4x+1l,6x+1l,9x+1l,a/4.5x,7x,a/4.5x,a/a open_sb=4x+1l,6x+1l,9x+1l,a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged"}
N=$T; if [ -n "${SAME:-}" ]; then N=1 LIST=100000 MINUTES=100000 LIST_ROUNDS=${LIST_ROUNDS:-3000000} ROUNDS=${ROUNDS:-200000000}; fi
make() { "$X/patch_make" --file "$FILE" --foreign "$MENU" --threads "$N" --least "${LEAST:-200}" --lone "${LONE:-0.67}" --starts "$OURS" --cards "$TABLES" "$@"; }
step() { # name, the file it leaves, command
  [ -s "$2" ] && return; local name=$1 left=$2; shift 2
  "$@" > "$name.out" 2> "$name.err" && [ -s "$left" ] && echo "$(date -u +%FT%TZ) $name" | tee -a steps.txt || { echo "$(date -u +%FT%TZ) $name FAILED: $(tail -n 1 "$name.err")" | tee -a steps.txt; exit 1; }
}
list() { make --seed "${LIST_SEED:-1319031}" --minutes "${LIST:-5}" --rounds "${LIST_ROUNDS:-1000000000000000}" --report "${LIST:-5}" --shares , --missing starts.part --out list.patch && mv starts.part starts.txt && rm -f list.patch; }
train() { make --seed "$SEED" --minutes "${MINUTES:-150}" --rounds "${ROUNDS:-1000000000000000}" --report 6 --keep 1 --shares starts.shares --missing "missing-$SEED.txt" --out "big-$SEED.part" --foreign-out "foreign-$SEED.patch" && mv "big-$SEED.part" "big-$SEED.patch"; }
step list starts.txt list
step shares starts.shares "$X/flop_starts" shares --file "$OURS" --tables "$TABLES" --list starts.txt --first "${FIRST:-1500}" --boards "${BOARDS:-600}" --seed "${SHARES_SEED:-1319015}" --threads "${SHARES_T:-4}" --out starts.shares
step "train-$SEED" "big-$SEED.patch" train
echo "$(date -u +%FT%TZ) finished: $(wc -c < "big-$SEED.patch") bytes, sha256 $(sha256sum "big-$SEED.patch" | cut -c1-16)" | tee -a steps.txt
