#!/bin/bash
# The longer training's dry run, $0, beside another job with nice 19 and one training thread (PLAN.md, part 7). From a clean checkout; LAB is the long practice's folder.
#   setsid nohup bash docs/research/runs/next_tree/long_training/dry_run/run.sh ~/long-dry > ~/long-dry.txt 2>&1 < /dev/null &
set -uo pipefail
echo 1000 > /proc/self/oom_score_adj; renice -n 19 $$ > /dev/null        # if memory runs out, this goes first and not the job beside it
D=${1:?a new folder outside the repo}; LAB=${LAB:-$HOME/long-practice-lab}; H=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$H/../../../../../.." && pwd); mkdir -p "$D"; D=$(cd "$D" && pwd); W="$D/run"; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$D/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 1500 "$2" | tr '\n' ' ')"; exit 1; }
cd "$ROOT" && [ -z "$(git status --porcelain -- engine tools)" ] || { log "FAILED: engine and tools have to be as committed"; exit 1; }
log "begin, commit $(git rev-parse HEAD)"
if [ ! -x "$W/engine-bin" ]; then
  mkdir -p "$W/src" && git archive --format=tar HEAD engine | tar x -C "$W/src" || exit 1
  (cd "$W/src/engine" && cargo build -j 2 --release --locked --bin trainer -p trainer && cargo build -j 2 --release --locked --bin abstraction-build -p abstraction) > "$D/build.txt" 2>&1 || stop "build" "$D/build.txt"
  cp "$W/src/engine/target/release/trainer" "$W/engine-bin"; cp "$W/src/engine/target/release/abstraction-build" "$D/"; log "BUILT"
fi
[ -s "$D/k5/river.abs" ] || "$D/abstraction-build" build --buckets 5 --seed 1 --threads 1 --out "$D/k5" > "$D/tables.txt" 2>&1 || stop "tables" "$D/tables.txt"
N=$("$W/engine-bin" info "$LAB/files/flopturn-25.bps" | python3 -c "import json,sys; print(json.load(sys.stdin)['slots'])") || exit 1
rm -rf "${W:?}/long-tree-dry" "${W:?}/bucket" "${W:?}/base" "${W:?}/plain"; log "the whole run, $N numbers"
env -i PATH="$PATH" HOME="$HOME" python3 "$H/rehearse.py" --root "$W" --tables "$D/k5" --own "$LAB/tables/flopturn" --lab "$LAB/files/flopturn.json" --places "$N" --threads 2 --shard-deals 2000 --outage > "$D/rehearse.txt" 2>&1 || stop "THE DRY RUN" "$D/rehearse.txt"
cp "$W/report.json" "$D/report.json"; log "THE DRY RUN HAS PASSED, commit $(git rev-parse HEAD)"
