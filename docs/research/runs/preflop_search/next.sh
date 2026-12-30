#!/bin/bash
# The big-raise patch for the next file, `five` (README.md, part 8): made and checked, one command a step. $0, offline, 4 cores and 15 GB a machine.
#   export OURS=.../strategy.bps TABLES=.../card-groups OUT=some/folder
#   export B='.../B-small.plcp?tables=.../buckets-200'          the outside bot
#   bash next.sh all                everything on one machine: the four steps below, one after the other
#   bash next.sh build              the programs, and a python for the learners (once a machine)
#   bash next.sh make               the patch: OUT/patch/big-1320003.patch, a piece of our bot. It never goes into the repository
#   bash next.sh check              every question of the rule, on this machine (PATCH=... if the patch lies elsewhere)
#   bash next.sh read               each question with its bar, from what is in OUT
# On several machines: WHAT= names the questions a machine answers (check's word below); `plain`, the half that needs no patch, can run while the patch is made.
#   WHAT="learners attack" bash next.sh plain
#   SAME=1 bash next.sh make      the same bits on every machine, on one thread (big.sh): each machine makes the patch for itself and it doesn't travel
# What is there isn't done again, so the same command goes on after a stop. Seeds BASE + 1 to BASE + 19, each named beside its step; BASE is 1,320,000 for `five` (part 8)
# and 1,320,140 for `four-flopturn` (part 11), whose patch is then OUT/patch/big-1320143.patch.
set -uo pipefail
BASE=${BASE:-1320000}
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); STEP=${1:?all, build, make, plain, check or read}; export OUT=${OUT:?}; mkdir -p "$OUT"
export T=${T:-$(nproc)} READ=${READ:-never-all-in+near-all-in+tiny-first} CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; BIN=${BIN:-$CARGO_TARGET_DIR/release}; export BIN; export X=${X:-$BIN/examples}
export PY=${PY:-$OUT/venv/bin/python} ABR6=${ABR6:-$BIN/abr6}; HOME_OF=$OUT; SEED=${SEED:-$((BASE + 3))}; PATCH=${PATCH:-$HOME_OF/patch/big-$SEED.patch}; WHAT=${WHAT:-copies weak outside learners attack council}
S="0.5,a/1,a/-"; L="0.66,a/1,a/-"; O="4x+1l,6x+1l,9x+1l,a"; R=${R:-4,a/2.25x,2.5,a}
# First raises to 4, 6 and 9 blinds; a re-raise of 4 pots, far over the file's own 2; third raises to 2.25 times (the file's own, but by somebody who raised big) and 2.5 pots.
MENU=${MENU:-"spec:pre_hu=$O/$R/a pre_mw=$O/$R/a open_sb=$O flop_mw=$S turn_mw=$L river_mw=$L limp=merged"}
learners() { # name, patch or none
  export SEEDS="$(seq -s " " $((BASE + 11)) $((BASE + 18)))" EVAL=$((BASE + 19))
  NAME=$1 PATCH=$2 OUT=$HOME_OF/learn-$1 STEPS="${STEPS:-short long before}" bash "$D/learn.sh"
}
case $STEP in
  all) for s in build make check read; do bash "$D/next.sh" $s || exit 1; done;;
  build)
    (cd "$ROOT/engine" && cargo build --release -p search -p abr6 -p exam --bin search --bin abr6 --example patch_make --example flop_starts --example preflop_forks --example forks) || exit 1
    [ -x "$PY" ] || { python3 -m venv "$OUT/venv" && "$PY" -m pip install -q torch numpy --index-url https://download.pytorch.org/whl/cpu && "$PY" -m pip install -q "$ROOT/engine/crates/py"; } || exit 1;;
  make) OUT=$HOME_OF/patch SEED=$SEED MENU=$MENU LIST_SEED=$((BASE + 1)) SHARES_SEED=$((BASE + 2)) FIRST=${FIRST:-2000} MINUTES=${MINUTES:-150} bash "$D/big.sh";;
  plain)
    for w in $WHAT; do case $w in
      learners) learners plain none;;
      attack) OUT=$HOME_OF/attack PATCH=none FORMS=none SETTINGS=wide-t WIDE=${WIDE:-22000} WIDE_SEED=$((BASE + 9)) bash "$D/attack.sh";;
    esac; done;;
  check)
    [ -s "$PATCH" ] || { echo "no patch at $PATCH"; exit 1; }
    F="$PATCH?from=1.6"; mkdir -p "$OUT/made"; echo "$(date -u +%FT%TZ) $WHAT" >> "$OUT/made/$(sha256sum "$PATCH" | cut -c1-64)" # Which patch it was: `read` wants one and the same
    for w in $WHAT; do case $w in
      copies) L=$HOME_OF WHO=patch FOLDER=weak PATCH=$F PARTS=copies COPIES_SEED=$((BASE + 6)) bash "$D/match.sh";;
      weak) L=$HOME_OF WHO=patch FOLDER=weak PATCH=$F PARTS=weak WEAK_SEED=$((BASE + 5)) W=${W:-1000} bash "$D/match.sh";;
      outside) OUT=$HOME_OF/outside PATCH=$F SEED=$((BASE + 7)) N=${N:-300} bash "$D/judge.sh";;
      learners) learners plain none; learners patched "$F";;
      attack) OUT=$HOME_OF/attack PATCH=$PATCH FORMS=from=1.6 SETTINGS=wide-t WIDE=${WIDE:-22000} WIDE_SEED=$((BASE + 9)) bash "$D/attack.sh";;
      council | council:*) # The hands that the second reading of part 7 needed, by kind. council:amateur is that kind alone.
        for k in amateur:160 learned:120 formula:60; do case $w in council | "council:${k%:*}") ;; *) continue;; esac
          OUT=$HOME_OF/council PATCH=$PATCH FROM=1.6 FORKS=$X/forks SEED=$((BASE + 10)) KINDS=${k%:*} COUNT=${COUNCIL:-${k#*:}} MINUTES=600 PAIRS=100 bash "$D/council.sh"; done;;
      *) echo "no question $w"; exit 2;;
    esac; done;;
  read) python3 "$D/read.py" rule "$OUT";;
  *) echo "no step $STEP"; exit 2;;
esac
