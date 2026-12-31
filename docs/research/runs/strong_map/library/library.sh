#!/bin/bash
# Six small files that differ on purpose (README.md): library.sh WORK [pot drip hammer quick careful caller]. $0, 4 cores, 11 GB of memory. Goes on where it stopped.
# Four threads practise together, so no two machines get the same file to the byte, only files of the same kind; the sha256 of each stands in WORK/made.txt.
# Each ends as ~/bots/lib-NAME/small.bps, its card groups as ~/abstraction/lib-NAME. SHORT=N practises every file N seconds only, into WORK/short, to try the script and to see the speed.
set -euo pipefail
W=${1:?}; shift; HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(git -C "$HERE" rev-parse --show-toplevel); HOME_OF=${BOTS_HOME:-$HOME}
mkdir -p "$W/bin" "$W/cards" "$HOME_OF/bots" "$HOME_OF/abstraction"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/log"; }
if [ ! -x "$W/bin/practise" ] || [ ! -x "$W/bin/abstraction-build" ] || [ ! -x "$W/bin/blueprint" ]; then
  export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$W/target}
  (cd "$ROOT/engine" && cargo build -q --release -p abstraction --bin abstraction-build && cargo build -q --release -p blueprint --bin blueprint && cargo build -q --release -p council --example practise)
  cp "$CARGO_TARGET_DIR/release/abstraction-build" "$CARGO_TARGET_DIR/release/blueprint" "$CARGO_TARGET_DIR/release/examples/practise" "$W/bin/"
fi
one() { # name, tree, goal (or -), practice seed, rounds expected, seconds, then how the cards are sorted
  local N=$1 TREE=$2 GOAL=$3 SEED=$4 EXPECT=$5 SECS=$6; shift 6; local D=$W/${SHORT:+short/}$N C=$W/cards/$N; mkdir -p "$D"
  [ ! -s "$D/small.bps" ] || return 0
  [ -s "$C/done" ] || { "$W/bin/abstraction-build" build "$@" --threads 4 --out "$C" > "$C.txt" 2>&1; echo 1 > "$C/done"; log "$N: cards are there"; }
  [ -z "${CARDS:-}" ] || return 0
  python3 "$ROOT/docs/research/runs/shared_tree/spec.py" "$TREE" "$C" "$HERE/trees.txt" 4 | python3 -c "
import json, sys
spec, goal = json.load(sys.stdin), sys.argv[1]
if goal != '-': spec['training']['goal'] = {k: float(x) for k, x in (g.split('=') for g in goal.split(','))}
print(json.dumps(spec))" "$GOAL" > "$D/spec.json"
  "$W/bin/practise" "$D/spec.json" "$SEED" GTDR 0 "$EXPECT" 0 "${SHORT:-$SECS}" "$D/raw" > "$D/train.txt" 2>&1
  [ -z "${SHORT:-}" ] || { log "$N, a try of $SHORT s: $(tail -n 1 "$D/train.txt")"; rm "$D"/raw-time.*; return 0; }
  "$W/bin/blueprint" small make "$D/raw-time.bps" "$D/making.bps" > "$D/small.txt" 2>&1
  "$W/bin/blueprint" small check "$D/raw-time.bps" "$D/making.bps" > "$D/check.txt" 2>&1; grep -q '"the_same":true' "$D/check.txt"
  rm "$D/raw-time.bps"; [ ! -e "$D/raw-time.marks" ] || rm "$D/raw-time.marks"
  mv "$D/making.bps" "$D/small.bps"
  mkdir -p "$HOME_OF/bots/lib-$N"; ln -sfn "$D/small.bps" "$HOME_OF/bots/lib-$N/small.bps"; ln -sfn "$C" "$HOME_OF/abstraction/lib-$N"
  echo "$N $(sha256sum "$D/small.bps" | cut -d ' ' -f 1) $(stat -c %s "$D/small.bps") $(grep -oE '"rounds":[0-9]+' "$D/train.txt" | head -1)" >> "$W/made.txt"; log "$N: $(tail -n 1 "$W/made.txt")"
}
for name in ${@:-pot drip hammer quick careful caller}; do
  case $name in
    pot) one pot pot - 1322731 90000000 3600 --buckets 100 --seed 1322721 ;;
    drip) one drip drip - 1322732 30000000 3600 --buckets 40 --seed 1322722 --river-feature equity --turn-histogram equity ;;
    hammer) one hammer hammer - 1322733 50000000 2700 --flop 120 --turn 60 --river 20 --seed 1322723 ;;
    quick) one quick quick - 1322734 5000000 480 --buckets 30 --opponent-clusters 3 --seed 1322724 ;;
    careful) one careful five scared=0.3 1322735 30000000 3600 --buckets 36 --seed 1322725 ;;
    caller) one caller five curious=0.15 1322736 30000000 3600 --buckets 36 --seed 1322726 ;;
    *) echo "no recipe for $name"; exit 2 ;;
  esac
done
log "ALL: $(cut -d ' ' -f 1 "$W/made.txt" 2>/dev/null | tr '\n' ' ')"
