#!/bin/bash
# Runs the searcher check's two jobs on lab files, at $0, as the two cloud runs would follow one
# another: the leaf build (tools/s1b_sc/leaf_build.py), then the play run (tools/s1b_sc/job.py) on what
# the first one kept.
#
#   bash lab.sh PHASE FILE ANCHOR TABLES BUCKETS ENGINE_SOURCE OUT LEAF_SEED
#
# PHASE is dry-run (or free-check); FILE the base and ANCHOR the anchor, two six-lean strategy
# files; TABLES their bucket tables, of BUCKETS buckets; ENGINE_SOURCE a copy of the commit's engine/
# (git archive), as tools/cloud ships it; OUT an empty folder: OUT/leaf and OUT/play are the two
# runs' checkpoint folders. Between the two, only the kept table and its record move across, as
# REUSE_ARTIFACTS moves them.
set -euo pipefail
PHASE=$1 FILE=$(realpath "$2") ANCHOR=$(realpath "$3") TABLES=$(realpath "$4") BUCKETS=$5
SRC=$(realpath "$6") OUT=$7 SEED=$8
DEALS=20000; [ "$PHASE" = dry-run ] && DEALS=2000
(cd "$SRC" && cargo build --release --locked -p search --bin search)
BIN=$SRC/target/release/search
mkdir -p "$OUT/leaf" "$OUT/play"
OUT=$(realpath "$OUT")
ln -f "$FILE" "$OUT/leaf/"
ln -f "$FILE" "$ANCHOR" "$OUT/play/"
cd "$(git rev-parse --show-toplevel)"
python3 - "$FILE" "$ANCHOR" "$TABLES" "$BUCKETS" "$SRC" "$OUT" "$DEALS" "$SEED" <<'PY'
import json, os, sys
from tools.s1b_b.job import sha256_of
f, anchor, tables, buckets, src, out, deals, seed = sys.argv[1:]


def named(p):
    return {"file": os.path.basename(p), "bytes": os.path.getsize(p), "sha256": sha256_of(p)}


json.dump({
    "mark3": named(f), "anchor": named(anchor),
    "tables": {"dir": tables, "bytes": {x: os.path.getsize(os.path.join(tables, x))
                                        for x in ("flop.abs", "turn.abs", "river.abs")}},
    "leaf": {"deals": int(deals), "lanes": 16, "seed": int(seed), "nodes": 45999,
             "buckets": int(buckets)},
    "engine_source": src,
    "bindings": {"cargo": os.popen("which cargo").read().strip(), "env": {}, "package": "py",
                 "features": "python", "library": "libpokerscribe_engine.so",
                 "module": "pokerscribe_engine.abi3.so"},
}, open(os.path.join(out, "lab.json"), "w"), indent=1)
PY
run() {   # PHASE FOLDER MODULE
  [ -f "$2/config.json" ] || python3 -m tools.s1b_sc.make_config "$1" --lab "$OUT" --out "$2/config.json"
  python3 -m "$3" --config "$2/config.json" --checkpoint-dir "$2" --engine "$BIN"
}
run leaf-build "$OUT/leaf" tools.s1b_sc.leaf_build
KEPT=r0s-kept-$(basename "$FILE").leaf
ln -f "$OUT/leaf/$KEPT" "$OUT/play/$KEPT"
cp "$OUT/leaf/s1b-r0s-leaf.json" "$OUT/play/"
run "$PHASE" "$OUT/play" tools.s1b_sc.job
