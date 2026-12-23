#!/bin/bash
# Runs the searcher check's jobs on lab files, at $0, as the cloud runs would follow one another:
#   (A) the leaf build (tools/s1b_sc/leaf_build.py), strength on what it kept (tools/s1b_sc/job.py), then
#       the exploiters on the same tables;
#   (B) strength on R+, whose tables come from a build of their own (the judged run's, on the cloud).
#
#   bash lab.sh SIZE R4 RPLUS TABLES BUCKETS ENGINE_SOURCE OUT LEAF_SEED \
#               [JUDGED_TREE JUDGED_LIB]
#
# SIZE is dry-run (or free-check); R4 and RPLUS two six-lean strategy files that stand in for Mark 3's
# two; TABLES their bucket tables, of BUCKETS buckets; ENGINE_SOURCE a copy of the commit's engine/
# (git archive), as tools/cloud ships it; OUT an empty folder: OUT/a and OUT/b hold each run's
# checkpoint folder. Between two runs only the files named in REUSE_ARTIFACTS move across.
# JUDGED_TREE and JUDGED_LIB are the judged run's code and its bindings, which play a stand-in for the
# judged run on RPLUS and its tables (dry_run/old_shards.py): without them (B) replays no shards.
set -euo pipefail
SIZE=$1 R4=$(realpath "$2") RPLUS=$(realpath "$3") TABLES=$(realpath "$4") BUCKETS=$5
SRC=$(realpath "$6") OUT=$7 SEED=$8 TREE=${9:-} LIB=${10:-}
DEALS=20000; [ "$SIZE" = dry-run ] && DEALS=2000
(cd "$SRC" && cargo build --release --locked -p search --bin search)
BIN=$SRC/target/release/search
mkdir -p "$OUT"/a/{leaf,strength-r4,exploiters-r4} "$OUT"/b/{leaf,strength-rplus}
OUT=$(realpath "$OUT")
cd "$(git rev-parse --show-toplevel)"

HERE=docs/research/runs/s1b/searcher_check
lab() {   # FOLDER BASE [JUDGED]: its lab.json
  python3 - "$SIZE" "$2" "$RPLUS" "$TABLES" "$BUCKETS" "$SRC" "$1" "$DEALS" "$SEED" "${3:-}" <<'PY'
import json, os, sys
from tools.s1b_b.job import sha256_of
size, f, anchor, tables, buckets, src, out, deals, seed, judged = sys.argv[1:]


def named(p):
    return {"file": os.path.basename(p), "bytes": os.path.getsize(p), "sha256": sha256_of(p)}


json.dump({
    "size": size, "mark3": named(f), "anchor": named(anchor),
    "judged": json.load(open(judged)) if judged else None,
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
}
run() {   # WAY PHASE MODULE FILE...
  local way=$1 phase=$2 module=$3 d=$OUT/$1/$2; shift 3
  [ "$phase" = leaf-build ] && d=$OUT/$way/leaf
  ln -f "$@" "$d/"
  [ -f "$d/config.json" ] || python3 -m tools.s1b_sc.make_config "$phase" --lab "$OUT/$way" --out "$d/config.json"
  python3 -m "$module" --config "$d/config.json" --checkpoint-dir "$d" --engine "$BIN"
}
play() {  # WAY PHASE FILE...: with the way's leaf tables and their record
  local way=$1 phase=$2 kept; kept=$(ls "$OUT/$1"/leaf/r0s-kept-*.leaf); shift 2
  cp "$OUT/$way/leaf/s1b-r0s-leaf.json" "$OUT/$way/$phase/"
  run "$way" "$phase" tools.s1b_sc.job "$@" "$kept"
}
lab "$OUT/a" "$R4"
run a leaf-build tools.s1b_sc.leaf_build "$R4"
play a strength-r4 "$R4"
play a exploiters-r4 "$R4" "$RPLUS"
lab "$OUT/b" "$RPLUS"
run b leaf-build tools.s1b_sc.leaf_build "$RPLUS"
if [ -n "$TREE" ]; then
  python3 $HERE/dry_run/old_shards.py "$TREE" "$LIB" "$RPLUS" "$(ls "$OUT"/b/leaf/r0s-kept-*.leaf)" \
    "$TABLES" "$OUT/b/judged"
  lab "$OUT/b" "$RPLUS" "$OUT/b/judged/judged.json"
fi
play b strength-rplus "$RPLUS"
