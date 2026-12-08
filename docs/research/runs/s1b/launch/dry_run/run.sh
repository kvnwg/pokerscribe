#!/bin/bash
# The launch job's dry run on the real engine, at $0 in a container: a lab file and k10 in
# Mark 3's and k200's place, --tiny sizes, S_pf (it has every component). README.md here.
#
# Set before running (nothing here names a session's folders):
#   DRY         an empty folder for the run's configs, results and logs
#   LAB         a six-lean blueprint file to stand in for Mark 3 (the dry run used lab_n,
#               retrained from p_lab/spec.json), and LAB_SHA256 its sha256
#   K10         the k10 abstraction tables (abstraction-build build --buckets 10)
#   ENGINE_LIB  a folder holding pokerscribe_engine built from this checkout (for read.py)
# Optional: RUSTUP_HOME (default ~/.rustup), CORES (default 4), SLOTS (default 4).
# The checkout must be clean: make_config refuses one with changes.
set -uo pipefail
: "${DRY:?}" "${LAB:?}" "${LAB_SHA256:?}" "${K10:?}" "${ENGINE_LIB:?}"
R=$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)
RUSTUP=${RUSTUP_HOME:-$HOME/.rustup}
CORES=${CORES:-4}
SLOTS=${SLOTS:-4}
export PYTHONPATH=$ENGINE_LIB
cd "$R"
echo "commit $(git rev-parse HEAD) $(git status --short | wc -l) changed files $(date -u +%FT%TZ)"
GOT=$(sha256sum "$LAB" | cut -d' ' -f1)
echo "lab sha256 $GOT"
[ "$GOT" = "$LAB_SHA256" ] || { echo "the lab file is not $LAB_SHA256"; exit 1; }
BYTES=$(stat -c %s "$LAB")
(cd engine && cargo build --release --locked -p search --bin search) > "$DRY/build.log" 2>&1 \
  || { echo "search build failed"; exit 1; }
SEARCH=$R/engine/target/release/search
COMMON=(--tiny --strategy-name lab_n.bps --strategy-bytes "$BYTES" --strategy-sha256 "$LAB_SHA256"
        --tables-dir "$K10" --tables-header "$K10" --tables-from "$K10" --engine-path "$R/engine"
        --cargo "$(command -v cargo)" --leaf-deals 20000 --leaf-seed 7 --pfleaf-deals 20000
        --pfleaf-seed 1301558 --slots "$SLOTS" --rustup-home "$RUSTUP")
folder() { mkdir -p "$DRY/$1" && ln -f "$LAB" "$DRY/$1/lab_n.bps"; }
job() {  # job CONFIG FOLDER LOG
  python -m tools.s1b_launch.job --config "$1" --checkpoint-dir "$DRY/$2" --engine "$SEARCH" \
    --cores "$CORES" > "$DRY/$3.out" 2> "$DRY/$3.err"
  echo "$3 exit $? $(date -u +%T)"
}
read_() {  # read_ PHASE FOLDER: the reading's exit, then its stop and verdict lines
  python -m tools.s1b_launch.read --config "$DRY/$1.json" --results "$DRY/$2" \
    --out "$DRY/$1.reading.json" > /dev/null 2> "$DRY/$1.read.err"
  echo "$1 read $?"
  grep -E '^(stop|verdict|not read)' "$DRY/$1.read.err"
}
# 1. The bench: the leaf and pfleaf built by the leaf job, every kind of shard.
python -m tools.s1b_launch.make_config --phase bench --searcher S_pf "${COMMON[@]}" \
  --out "$DRY/bench.json" > "$DRY/bench.cfg.out" || { echo "bench config failed"; exit 1; }
folder B && job "$DRY/bench.json" B bench
read_ bench B
# 2. The leave-one-out: a new machine with the bench's parts (REUSE_ARTIFACTS), nothing built.
python -m tools.s1b_launch.make_config --phase loo --searcher S_pf --bench "$DRY/B" "${COMMON[@]}" \
  --out "$DRY/loo.json" > "$DRY/loo.cfg.out" || { echo "loo config failed"; exit 1; }
folder L && cp "$DRY"/B/part-*.leafpart "$DRY/L/" && job "$DRY/loo.json" L loo
read_ loo L
# 3. The gate, stopped by SIGTERM once 12 shards are done, then started again.
python -m tools.s1b_launch.make_config --phase gate --searcher S_pf --edge 10 --bench "$DRY/B" \
  "${COMMON[@]}" --out "$DRY/gate.json" > "$DRY/gate.cfg.out" || { echo "gate config failed"; exit 1; }
folder G && cp "$DRY"/B/part-*.leafpart "$DRY/G/"
python -m tools.s1b_launch.job --config "$DRY/gate.json" --checkpoint-dir "$DRY/G" --engine "$SEARCH" \
  --cores "$CORES" > "$DRY/gate1.out" 2> "$DRY/gate1.err" &
P=$!
while kill -0 $P 2>/dev/null && [ "$(ls "$DRY"/G/*.done.json 2>/dev/null | wc -l)" -lt 12 ]; do sleep 5; done
kill -TERM $P; wait $P
echo "gate first start exit $? with $(ls "$DRY"/G/*.done.json | wc -l) done $(date -u +%T)"
job "$DRY/gate.json" G gate2
read_ gate G
echo "all done $(date -u +%T)"
