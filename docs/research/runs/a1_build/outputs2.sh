#!/bin/bash
# outputs2.sh VARIANT: bucket tables, blueprint training (1 thread, fixed seed) and LBR
set -euo pipefail
V=$1
. "$(dirname "$0")/common.sh"
B=$TGT/$V/release
O=$OUT/$V; mkdir -p "$O"
W=$WORK/$V/train
rm -rf "$W"; mkdir -p "$W"
# 1. bucket tables, 10 buckets (the base build's are $ABS10)
if [ "$V" != base ]; then
  "$B/abstraction-build" build --out "$W/k10" --buckets 10 > "$W/abs.log" 2>&1
  (cd "$W/k10" && sha256sum *.abs) > "$O/abs.sha256"
else
  (cd "$ABS10" && sha256sum *.abs) > "$O/abs.sha256"
fi
# 2. blueprint training on the base build's tables, 1 thread (deterministic), fixed seed
cat > "$W/spec.json" <<EOF
{"stack_bb": 20, "menu": "standard", "abstraction": "$ABS10",
 "training": {"seed": 1, "threads": 1, "compact_scale": 100.0, "regret_floor": -3100000.0,
              "linear": [200000, 20000000], "pruning": null}}
EOF
"$B/blueprint" train --spec "$W/spec.json" --dir "$W/run" --until 3000000 > "$W/train.log" 2>&1
# The strategy file's header records train_seconds (a time), and its checksum covers the
# header: so the checkpoint is hashed whole, the strategy file as its header without
# train_seconds and its probabilities.
(cd "$W/run" && sha256sum checkpoint.ckpt) > "$O/blueprint.sha256"
python3 - "$W/run/strategy-3000000.bps" >> "$O/blueprint.sha256" <<'PY'
import hashlib, json, struct, sys
b = open(sys.argv[1], "rb").read()
n = struct.unpack("<I", b[12:16])[0]
head = json.loads(b[16:16 + n]); head.pop("train_seconds")
print(hashlib.sha256(json.dumps(head, sort_keys=True).encode()).hexdigest(), " strategy header without train_seconds")
print(hashlib.sha256(b[16 + n:-8]).hexdigest(), " strategy probabilities")
PY
# 3. LBR against it, fixed seed
"$B/blueprint" lbr --strategy "$W/run/strategy-3000000.bps" --settings fcpa14 --hands 2000 --seed 5 > "$W/lbr.json" 2>/dev/null
python3 - "$W/lbr.json" > "$O/lbr.stripped" <<'EOF'
import json, re, sys
T = re.compile(r"(elapsed|seconds|_ms$|per_second|time|memory|rss|peak|load|^strategy$)")
def strip(x):
    if isinstance(x, dict): return {k: strip(v) for k, v in x.items() if not T.search(k)}
    if isinstance(x, list): return [strip(v) for v in x]
    return x
for line in open(sys.argv[1]):
    if line.strip(): print(json.dumps(strip(json.loads(line)), sort_keys=True))
EOF
echo "outputs2 of $V done"
