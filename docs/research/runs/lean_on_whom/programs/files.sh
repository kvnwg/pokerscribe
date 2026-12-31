#!/bin/bash
# The library, stranger C and its sibling (../README.md, part 1): files.sh WORK. $0, 4 cores, about 1 hour and 45 minutes. Goes on where it stopped.
# Ours, its mend, A, A', B and B' are ../../siblings/programs/files.sh's, in the same folder. $BIN: a folder with abstraction-build and practise.
set -uo pipefail
W=${1:?}; H=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/log"; }
cards() { # name, card groups, their seed
  [ -s "$W/$1/done" ] || { "$BIN/abstraction-build" build --buckets "$2" --seed "$3" --threads 4 --out "$W/$1" > "$W/$1.txt" 2>&1 && echo 1 > "$W/$1/done" && log "cards $1"; } || { log "CARDS $1 FAILED"; exit 1; }
}
train() { # name, tree, cards, seed, rounds expected (they set the discounts), seconds
  [ ! -s "$W/$1.bps" ] || return 0
  python3 "$H/../shared_tree/spec.py" "$2" "$W/$3" "$H/trees.txt" 4 > "$W/$1.json"
  "$BIN/practise" "$W/$1.json" "$4" GTDR 0 "$5" 0 "$6" "$W/$1" > "$W/$1-train.txt" 2>&1 && mv "$W/$1-time.bps" "$W/$1.bps" && rm -f "$W/$1-time.marks" && log "trained $1" || { log "TRAINING $1 FAILED"; exit 1; }
}
cards l25 25 1322681; train L1 lean l25 1322682 10000000 480
cards l15 15 1322683; train L2 six l15 1322684 7000000 600
cards l30 30 1322685; train L3 rich2 l30 1322686 7000000 600
cards l40 40 1322687; train L4 low l40 1322688 3500000 180
cards l10 10 1322689; train L5 high l10 1322690 10000000 480
cards c35 35 1322691; train C wide c35 1322692 9000000 900
cards c35u 35 1322693; train C2 wide c35u 1322694 9000000 900
log "all"
