#!/bin/bash
# Runs the searcher check's job on a lab file, at $0: the dry run or the free check.
#
#   bash lab.sh PHASE FILE TABLES ENGINE_SOURCE OUT LEAF_SEED
#
# PHASE is dry-run or free-check; FILE a six-lean strategy file; TABLES its bucket tables;
# ENGINE_SOURCE a copy of the commit's engine/ (git archive), as tools/cloud ships it; OUT an empty
# folder for the job (its checkpoint folder). It builds `search` from that source, then the leaf
# tables if FILE.leaf isn't there (20,000 deals; 2,000 for the dry run), puts FILE, the tables'
# record and the kept link in OUT as REUSE_ARTIFACTS would, writes the config and starts the job.
set -euo pipefail
PHASE=$1 FILE=$(realpath "$2") TABLES=$(realpath "$3") SRC=$(realpath "$4") OUT=$5 SEED=$6
ROOT=$(git rev-parse --show-toplevel)
DEALS=20000; [ "$PHASE" = dry-run ] && DEALS=2000
(cd "$SRC" && cargo build --release --locked -p search --bin search)
BIN=$SRC/target/release/search
[ -f "$FILE.leaf" ] || "$BIN" leaf --strategy "$FILE" --tables "$TABLES" --deals $DEALS --lanes 16 \
  --threads 4 --seed "$SEED" >"$FILE.leaf-header.json" 2>"$FILE.leaf.err"
mkdir -p "$OUT"
B=$(basename "$FILE")
ln -f "$FILE" "$OUT/$B"
ln -f "$FILE.leaf" "$OUT/r0s-kept-$B.leaf"
cd "$ROOT"
python3 - "$FILE" "$TABLES" "$SRC" "$OUT" "$DEALS" "$SEED" <<'PY'
import json, os, sys
from tools.s1b_b.job import sha256_of
f, tables, src, out, deals, seed = sys.argv[1:]
size, sha = os.path.getsize, sha256_of
leaf = f + ".leaf"
kept = {"name": "r0s-kept-" + os.path.basename(leaf), "sha256": sha(leaf), "bytes": size(leaf)}
json.dump({"state": "done", "deals": int(deals), "seed": int(seed), "bytes": size(leaf),
           "kept": kept, "attempts": []}, open(os.path.join(out, "s1b-r0s-leaf.json"), "w"))
json.dump({
    "mark3": {"file": os.path.basename(f), "bytes": size(f), "sha256": sha(f)},
    "tables": {"dir": tables, "bytes": {x: size(os.path.join(tables, x))
                                        for x in ("flop.abs", "turn.abs", "river.abs")}},
    "leaf": {"deals": int(deals), "lanes": 16, "seed": int(seed), "keep": True,
             "sha256": kept["sha256"]},
    "engine_source": src,
    "bindings": {"cargo": os.popen("which cargo").read().strip(), "env": {}, "package": "py",
                 "features": "python", "library": "libpokerscribe_engine.so",
                 "module": "pokerscribe_engine.abi3.so"},
}, open(os.path.join(out, "lab.json"), "w"), indent=1)
PY
[ -f "$OUT/config.json" ] || python3 -m tools.s1b_sc.make_config "$PHASE" --lab "$OUT" --out "$OUT/config.json"
exec python3 -m tools.s1b_sc.job --config "$OUT/config.json" --checkpoint-dir "$OUT" --engine "$BIN"
