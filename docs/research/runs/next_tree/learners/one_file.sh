#!/bin/bash
# How much does somebody who learns for a million hands win from five of a file that lies on THIS machine? $0, offline, 4 cores. FILES.md says it in words.
#   FILES="six=/path/six-160.bps wide=/path/wide-160.bps mwi=/path/mwi-160.bps" CARDS=/path/k36 bash docs/research/runs/next_tree/learners/one_file.sh
# From a checkout of claude/next-tree-1 (or of a branch that has it). FILES: names and files, all trained with the card tables in CARDS; the first one is the
# one that is asked about. It builds its programs in $W by itself. The same command goes on after a stop. Nothing is pushed, nothing outside $W is written.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); W=${W:-$HOME/learners-of-a-file}; mkdir -p "$W/out"; O="$W/out"
PEOPLE=c57637a0b            # claude/people-kind-1: the learner, and the reading rules mended (tiny-check is the one that stays, small-bets is out)
SHARED=affdc3680            # claude/shared-tree-1: trees whose lines share their copies
HANDS=${HANDS:-1000000}; SESSIONS=${SESSIONS:-300}; TRAIN=${TRAIN:-1319711 1319712}; JUDGE=${JUDGE:-1319713}    # as in README.md, parts A and C: the same cards
RULES=${RULES:-tiny-check plain}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
for x in ${FILES:?} "tables=${CARDS:?}/river.abs"; do [ -s "${x#*=}" ] || { log "missing: $x"; exit 1; }; done
awk '/^MemAvailable/ {exit $2 < 7000000}' /proc/meminfo || { log "less than 7 GB of memory free: something else runs"; exit 1; }

# 1. The programs: both branches' engines together, in a checkout of their own.
S="$W/src"; export CARGO_TARGET_DIR="$W/target"; PY=${PY:-$W/venv/bin/python}
if [ ! -s "$W/built" ]; then
  log "build"
  { git -C "$ROOT" fetch -q origin claude/people-kind-1 claude/shared-tree-1
    [ -d "$S" ] || git -C "$ROOT" worktree add -q --detach "$S" "$PEOPLE"
    git -C "$S" merge-base --is-ancestor "$SHARED" HEAD || git -C "$S" -c user.name=lab -c user.email=lab@localhost merge -q -X ours --no-edit "$SHARED"
    [ -x "$PY" ] || python3 -m venv "$W/venv"
    "$PY" -c "import torch, numpy" 2>/dev/null || "$PY" -m pip install -q numpy torch --index-url https://download.pytorch.org/whl/cpu || "$PY" -m pip install -q numpy torch
    "$PY" -m pip install -q --no-deps --force-reinstall "$S/engine/crates/py"
    (cd "$S/engine" && cargo build --release -p abr6 --example moves) && "$PY" -c "import torch, pokerscribe_engine" && echo yes > "$W/built"; } > "$W/build.log" 2>&1
  [ -s "$W/built" ] || stop "the build" "$W/build.log"
fi

# 2. Learn, as many side by side as the memory holds (2 to 3 GB each), then the same 300,000 hands for everybody.
name() { echo "blueprint:$2?tables=$CARDS&read=never-all-in+near-all-in$([ "$1" = plain ] || echo "+$1")&map=1"; }
learn() { # the rule, NAME=FILE, the seed
  local n="${2%%=*}-$1-$3"; [ -s "$O/$n/done.json" ] && return
  OMP_NUM_THREADS=1 "$PY" "$S/docs/research/runs/adapting/learn.py" --against "any:$(name "$1" "${2#*=}")" --grid wide-t --hands "$HANDS" --seed "$3" --out "$O/$n" > "$O/$n.log" 2>&1 \
    && log "learned $n" || log "FAILED learning $n: $(tail -c 200 "$O/$n.log")"
}
export -f name learn log; export O PY S CARDS HANDS W
free=$(awk '/^MemAvailable/ {print int($2 / 3000000)}' /proc/meminfo); at_once=${AT_ONCE:-$((free > 4 ? 4 : free))}
for r in $RULES; do for s in $TRAIN; do for f in $FILES; do echo "$r $f $s"; done; done; done | xargs -P "$at_once" -L 1 bash -c 'learn "$@"' _
for r in $RULES; do for s in $TRAIN; do for f in $FILES; do n="${f%%=*}-$r-$s"; j="$O/judged-$n.csv"
  [ -s "$j" ] || [ ! -s "$O/$n/done.json" ] || { "$W/target/release/examples/moves" --policy "$O/$n/policy-$HANDS.json" --five "$(name "$r" "${f#*=}")" --seed "$JUDGE" --sessions "$SESSIONS" --threads 4 \
    --out "$j.part" > "${j%.csv}.txt" 2>&1 && mv "$j.part" "$j" && log "judged $n" || log "FAILED judging $n: $(tail -c 200 "${j%.csv}.txt")"; }
done; done; done
python3 "$D/one_file.py" "$O" "$RULES" "$TRAIN" $FILES | tee "$O/table.txt" && log "done: $O/table.txt"
