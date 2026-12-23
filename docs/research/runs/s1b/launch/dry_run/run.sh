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
# This is the record of a finished run, on the multiway setting judged on 13 Dec 2026. Since 23 Dec
# 2026 make_config and job refuse that setting (tools/multiway_guard.py), so play it again from
# its own commit (README.md), not from a later checkout.
set -uo pipefail
: "${DRY:?}" "${LAB:?}" "${LAB_SHA256:?}" "${K10:?}" "${ENGINE_LIB:?}"
R=$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)
RUSTUP=${RUSTUP_HOME:-$HOME/.rustup}
CORES=${CORES:-4}
SLOTS=${SLOTS:-4}
export PYTHONPATH=$ENGINE_LIB
cd "$R"
echo "commit $(git rev-parse HEAD) $(git status --short | wc -l) changed files $(date -u +%FT%TZ)"
LAB=$(readlink -f "$LAB")   # a symlink would plan its own size and be linked as a link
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
# 3. The gate in two launches (PLAN.md, row q): C1, the strength part and the reported rows;
# C2, the exploiters, stopped by SIGTERM once 12 shards are done, then started again. Both
# configs are made together. At these sizes C1 reads FAIL; C2 runs anyway, to check it (a real
# C2 is launched only on NEXT). Then both read together. The exploiters are read as LAUNCH.md
# reads them (the manager's rule: the cheapest of j, r and s at the bench's sds and rates),
# sized from the bench's reading; under r or s R0 plays one shard more than C.
GATE_X=(--exploiters cheapest --sd-from "$DRY/bench.reading.json")
for P in strength exploiters; do
  L=gate-${P:0:1}
  python -m tools.s1b_launch.make_config --phase gate --part $P --searcher S_pf --edge 10 \
    --bench "$DRY/B" "${COMMON[@]}" "${GATE_X[@]}" --out "$DRY/$L.json" > "$DRY/$L.cfg.out" \
    || { echo "gate $P config failed"; exit 1; }
done
folder C1 && cp "$DRY"/B/part-*.leafpart "$DRY/C1/" && job "$DRY/gate-s.json" C1 gate-s
read_ gate-s C1
folder C2 && cp "$DRY"/B/part-*.leafpart "$DRY/C2/"
python -m tools.s1b_launch.job --config "$DRY/gate-e.json" --checkpoint-dir "$DRY/C2" \
  --engine "$SEARCH" --cores "$CORES" > "$DRY/gate-e1.out" 2> "$DRY/gate-e1.err" &
P=$!
while kill -0 $P 2>/dev/null && [ "$(ls "$DRY"/C2/*.done.json 2>/dev/null | wc -l)" -lt 12 ]; do sleep 5; done
kill -TERM $P; wait $P
echo "gate-e first start exit $? with $(ls "$DRY"/C2/*.done.json | wc -l) done $(date -u +%T)"
job "$DRY/gate-e.json" C2 gate-e2
python -m tools.s1b_launch.read --config "$DRY/gate-s.json" --results "$DRY/C1" \
  --config "$DRY/gate-e.json" --results "$DRY/C2" --out "$DRY/gate-se.reading.json" \
  > /dev/null 2> "$DRY/gate-se.read.err"
echo "gate-se read $?"
grep -E '^(verdict|not read)' "$DRY/gate-se.read.err"
# 4. The whole gate in one launch (--part all), to compare: the same shards, the same results.
python -m tools.s1b_launch.make_config --phase gate --searcher S_pf --edge 10 --bench "$DRY/B" \
  "${COMMON[@]}" "${GATE_X[@]}" --out "$DRY/gate.json" > "$DRY/gate.cfg.out" \
  || { echo "gate config failed"; exit 1; }
folder G && cp "$DRY"/B/part-*.leafpart "$DRY/G/" && job "$DRY/gate.json" G gate
read_ gate G
python3 "$R/docs/research/runs/s1b/launch/dry_run/same_results.py" "$DRY/gate.json" "$DRY/G" \
  "$DRY/gate-s.json" "$DRY/C1" "$DRY/gate-e.json" "$DRY/C2"
python3 "$R/docs/research/runs/s1b/launch/dry_run/same_results.py" --readings \
  "$DRY/gate.reading.json" "$DRY/gate-se.reading.json"
echo "all done $(date -u +%T)"
