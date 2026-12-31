#!/bin/bash
# The panel's four advisers by their recipes: advisers.sh WORK [near elder other coarse]. $0, 4 cores, 11 GB of memory, 10 GB of disk; all four take about 3 hours and 20 minutes. Goes on where it stopped.
# Four threads practise together, so no two machines get the same file to the byte, only files of the same kind; the sha256 of each stands in WORK/made.txt. Each ends as ~/bots/NAME/small.bps, its card groups as ~/abstraction/GROUPS.
# SHORT=N practises every file N seconds only (to try the script).
set -euo pipefail
W=${1:?}; shift; ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); T=$ROOT/docs/research/runs/shared_tree; HOME_OF=${BOTS_HOME:-$HOME}
mkdir -p "$W/bin" "$HOME_OF/bots" "$HOME_OF/abstraction"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/log"; }
if [ ! -x "$W/bin/practise" ] || [ ! -x "$W/bin/abstraction-build" ] || [ ! -x "$W/bin/blueprint" ]; then
  export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$W/target}
  (cd "$ROOT/engine" && cargo build -q --release -p abstraction --bin abstraction-build && cargo build -q --release -p blueprint --bin blueprint && cargo build -q --release -p council --example practise)
  cp "$CARGO_TARGET_DIR/release/abstraction-build" "$CARGO_TARGET_DIR/release/blueprint" "$CARGO_TARGET_DIR/release/examples/practise" "$W/bin/"
fi
one() { # name, tree, its card groups' name, how many, their seed, practice seed, rounds expected, seconds
  local D=$W/$1; mkdir -p "$D"
  [ ! -s "$D/small.bps" ] || return 0
  [ -s "$W/$3/done" ] || { "$W/bin/abstraction-build" build --buckets "$4" --seed "$5" --threads 4 --out "$W/$3" > "$W/$3.txt" 2>&1; echo 1 > "$W/$3/done"; }
  log "$1: cards are there"
  python3 "$T/spec.py" "$2" "$W/$3" "$T/trees.txt" 4 > "$D/spec.json"
  "$W/bin/practise" "$D/spec.json" "$6" GTDR 0 "$7" 0 "${SHORT:-$8}" "$D/raw" > "$D/train.txt" 2>&1
  "$W/bin/blueprint" small make "$D/raw-time.bps" "$D/making.bps" > "$D/small.txt" 2>&1
  "$W/bin/blueprint" small check "$D/raw-time.bps" "$D/making.bps" > "$D/check.txt" 2>&1; grep -q '"the_same":true' "$D/check.txt"
  rm "$D/raw-time.bps"; [ ! -e "$D/raw-time.marks" ] || rm "$D/raw-time.marks"
  mv "$D/making.bps" "$D/small.bps"
  mkdir -p "$HOME_OF/bots/$1"; ln -sfn "$D/small.bps" "$HOME_OF/bots/$1/small.bps"; ln -sfn "$W/$3" "$HOME_OF/abstraction/$3"
  echo "$1 $(sha256sum "$D/small.bps" | cut -d ' ' -f 1) $(stat -c %s "$D/small.bps") $4 $5 $(grep -oE '"rounds":[0-9]+' "$D/train.txt" | head -1)" >> "$W/made.txt"; log "$1: $(tail -n 1 "$W/made.txt")"
}
for name in ${@:-near elder other coarse}; do
  case $name in
    near) one near five k60n 60 1321880 1321881 30000000 3600 ;;
    elder) one elder mwi-s k60e 60 1322183 1322184 18000000 2100 ;;
    other) one other third k40o 40 1322185 1322186 25000000 1800 ;;
    coarse) one coarse five k12c 12 1322181 1322182 30000000 3600 ;;
    *) echo "no recipe for $name"; exit 2 ;;
  esac
done
log "ALL MADE: $(cut -d ' ' -f 1 "$W/made.txt" | tr '\n' ' ')"
