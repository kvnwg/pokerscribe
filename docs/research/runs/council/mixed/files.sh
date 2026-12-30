#!/bin/bash
# The two lab files of README.md: files.sh WORK (a folder outside the repository). $0, 4 cores, about 1 hour and 45 minutes. Goes on where it stopped.
set -uo pipefail
W=${1:?}; ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); B=$ROOT/engine/target/release; TREES=$ROOT/docs/research/runs/shared_tree; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/log"; }
cards() { # name, card groups, their seed
  [ -s "$W/$1/done" ] && return
  "$W/bin/abstraction-build" build --buckets "$2" --seed "$3" --threads 4 --out "$W/$1" > "$W/$1.txt" 2>&1 && echo 1 > "$W/$1/done" || { log "CARDS $1 FAILED"; exit 1; }; log "cards $1"
}
train() { # name, tree, card groups, seed, rounds expected, seconds
  [ -s "$W/$1.bps" ] && return
  python3 "$TREES/spec.py" "$2" "$W/$3" "$TREES/trees.txt" 4 > "$W/$1.json"
  "$W/bin/practise" "$W/$1.json" "$4" GTDR 0 "$5" 0 "$6" "$W/$1" > "$W/$1-train.txt" 2>&1 && mv "$W/$1-time.bps" "$W/$1.bps" || { log "TRAINING $1 FAILED"; exit 1; }; log "trained $1"
}
mkdir -p "$W/bin"; for x in abstraction-build examples/practise; do [ -x "$W/bin/${x##*/}" ] || cp "$B/$x" "$W/bin/"; done
cards k60 60 1; cards k60s 60 1317628
train ours five k60 1320561 "${OURS_ROUNDS:-30000000}" 3600
train stranger mwi-s k60s 1320562 "${THEIR_ROUNDS:-18000000}" 2100
log "both there"
# A second stranger for ../alone/STRONG_TABLES.md: other bet sizes than either (tree `third`), 40 card groups.
[ -n "${SECOND:-}" ] && { cards k40t 40 1320564; train stranger2 third k40t 1320563 "${SECOND_ROUNDS:-25000000}" 1800; log "the second stranger too"; }
# Candidates for a stranger that looks as strange to the council's notes as the real ones do (../alone/STRONG_TABLES.md): few card groups, or little practice.
[ -n "${THIRD:-}" ] && { cards k10t 10 1320573; train stranger3 third k10t 1320574 "${THIRD_ROUNDS:-20000000}" 900; train stranger4 third k40t 1320575 "${FOURTH_ROUNDS:-2000000}" 240; log "the candidates"; }
exit 0
