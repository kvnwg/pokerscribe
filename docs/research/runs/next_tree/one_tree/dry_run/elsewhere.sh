#!/bin/bash
# The dry runs on another machine, one after the other ($0; 4 cores, 14 GB of memory, 30 GB of free disk; about 100 minutes, estimated):
#   setsid nohup bash docs/research/runs/next_tree/one_tree/dry_run/elsewhere.sh ~/one-tree-dry > ~/one-tree-dry.txt 2>&1 < /dev/null &
# From a clean checkout of claude/next-tree-1 or of a branch that has it merged. Nothing else may use much memory beside it. The same command goes on after a stop:
# a step that has passed isn't done again. Everything that counts lies in DIR/reports; steps.txt there has one line for every step.
# With a second word, `five` or `wide`: only that tree, from start to end, once more (about 25 minutes). That is the last look before the launch, on the very commit
# that will be launched. If the engine has changed since the program was built, it is built again, whatever is asked for.
set -uo pipefail
D=${1:?a new folder outside the repo}; ONLY=${2:-}; mkdir -p "$D/reports"; D=$(cd "$D" && pwd); O="$D/reports"; H=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$H/../../../../../.." && pwd)
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$O/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 1500 "$2" | tr '\n' ' ')"; exit 1; }
had() { grep -q " $1$" "$O/steps.txt" 2> /dev/null; }
case "$ONLY" in ""|five|wide) ;; *) echo "the second word is five, wide or nothing"; exit 1;; esac
cd "$ROOT" && [ -z "$(git status --porcelain -- engine tools)" ] || { log "FAILED: engine and tools have to be as committed"; exit 1; }
[ "$(awk '/^MemAvailable/ {printf "%d", $2 / 976563}' /proc/meminfo)" -ge 12 ] || { log "FAILED: 12 GB of free memory are needed"; exit 1; }
[ "$(df --output=avail -B1000000000 "$D" | tail -1 | tr -d ' ')" -ge 28 ] || had "WIDE PASSED" || { log "FAILED: 28 GB of free disk are needed"; exit 1; }
log "begin, commit $(git rev-parse HEAD)"
# Without the cloud variables of this machine, as a new one starts.
run() { env -i PATH="$PATH" HOME="$HOME" python3 "$H/$1" "${@:2}"; }
run rehearse.py --help > "$D/python.txt" 2>&1 || stop "python" "$D/python.txt"

# 1. The program from the committed engine, and card tables with 5 groups a street.
ENGINE=$(git rev-parse HEAD:engine)
if [ "$(cat "$D/engine.tree" 2> /dev/null)" != "$ENGINE" ]; then
  rm -rf "${D:?}/wide/src" "${D:?}/wide/engine-bin" "${D:?}/five/src" "${D:?}/five/engine-bin" "${D:?}/engine.tree"
  mkdir -p "$D/wide/src" && git archive --format=tar HEAD engine | tar x -C "$D/wide/src" || exit 1
  (cd "$D/wide/src/engine" && cargo build --release --locked --bin trainer -p trainer && cargo build --release --locked --bin abstraction-build -p abstraction) > "$D/build.txt" 2>&1 || stop "build" "$D/build.txt"
  B="$D/wide/src/engine/target/release"; cp "$B/trainer" "$D/wide/engine-bin"; cp "$B/abstraction-build" "$D/abstraction-build"
  [ -s "$D/k5/river.abs" ] || "$D/abstraction-build" build --buckets 5 --seed 1 --threads 4 --out "$D/k5" > "$D/tables.txt" 2>&1 || stop "tables" "$D/tables.txt"
  # The very tables of the runs before. `abstraction-build check` also asks how finely single hands are told apart, and 5 groups can't pass that.
  (cd "$D/k5" && sha256sum flop.abs turn.abs river.abs) > "$O/k5.sha256"
  cmp "$O/k5.sha256" - > "$D/tables.txt" 2>&1 << 'SUMS' || stop "tables, not those of the runs before" "$D/tables.txt"
d3e35e5e8ffc6b6fe95c1f05439dd48c7c0cd46a1c37d8cfa46285b64542e77e  flop.abs
a0282e43f2fc404d58c05e046491dadd6aef8caab27a43b3fb72625d600ea40b  turn.abs
f385e1058722b4be6c857e813fd2eec3636ff364d1b4493ea2f203dc8c21fc3a  river.abs
SUMS
  echo "$ENGINE" > "$D/engine.tree"; log "BUILT"
fi
whole() { # name, form, options
  local W="$D/$1"; [ -z "$ONLY" ] && had "${1^^} PASSED" && return
  [ -x "$W/engine-bin" ] || { mkdir -p "$W" && cp -r "$D/wide/src" "$W/src" && cp "$D/wide/engine-bin" "$W/engine-bin"; }
  # Half a try leaves its folders: they go, all of it made by this script.
  rm -rf "${W:?}/one-tree-dry" "${W:?}/bucket" "${W:?}/base" "${W:?}/plain"
  log "$1: the whole run"
  # The first file must come well after the 20 seconds in which the speed is read, also on a machine with 6,000 rounds a second.
  run rehearse.py --root "$W" --tables "$D/k5" --form "$2" --at 160000,300000,440000 --shard-deals 2000 "${@:3}" > "$O/rehearse-$1.txt" 2>&1 || stop "${1^^}" "$O/rehearse-$1.txt"
  cp "$W/report.json" "$O/report-$1.json"; log "${1^^} PASSED"
}
if [ -n "$ONLY" ]; then whole "$ONLY" "$ONLY" --outage; log "THE LAST LOOK HAS PASSED: $ONLY, commit $(git rev-parse HEAD)"; exit 0; fi
# 2. `wide`, from start to end: a Spot stop, a new machine with an empty disk, and a last file that doesn't get through at first.
whole wide wide --outage
# 3. What comes after the training: the small form, the exam's tables, BR6.
if ! had "AFTER PASSED"; then
  log "after the training"; bash "$H/after.sh" "$D/wide" "$D/k5" > "$O/after-wide.txt" 2>&1 && grep -q "AFTER: PASSED" "$O/after-wide.txt" || stop "AFTER" "$O/after-wide.txt"
  rm -rf "${D:?}/wide/after" "${D:?}/wide/bucket" "${D:?}/wide/one-tree-dry"; log "AFTER PASSED"
fi
# 4. The short look at `five` on the real trainer. With this the kit can close.
if ! had "FIVE-START PASSED"; then
  log "five: the short look"; run start.py --root "$D/wide" --tables "$D/k5" --form five --at 40000,60000,80000 > "$O/start-five.txt" 2>&1 || stop "FIVE-START" "$O/start-five.txt"
  cp "$D/wide/start-five.json" "$O/"; log "FIVE-START PASSED"
fi
# 5. `five`, from start to end. LAUNCH.md asks for it before a launch with `five`.
whole five five --outage
log "THE END"
