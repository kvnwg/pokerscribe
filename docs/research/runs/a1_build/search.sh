#!/bin/bash
# search.sh VARIANT: search leaf tables and a search match on the base build's blueprint
set -euo pipefail
V=$1
. "$(dirname "$0")/common.sh"
B=$TGT/$V/release
O=$OUT/$V; mkdir -p "$O"
W=$WORK/$V/search
rm -rf "$W"; mkdir -p "$W"
cp "$WORK/base/train/run/strategy-3000000.bps" "$W/s.bps"
"$B/search" leaf --strategy "$W/s.bps" --deals 2000000 --seed 7 --lanes 16 > "$W/leaf.log" 2>&1
# The file's header names the strategy file's path (a different folder for each build) and
# its build time (seconds): the header is hashed without those two, and the values whole.
python3 - "$W/s.bps.leaf" > "$O/leaf.sha256" <<'PY'
import hashlib, json, struct, sys
b = open(sys.argv[1], "rb").read()
assert b[:8] == b"PSLEAF1\n"
n = struct.unpack("<Q", b[8:16])[0]
head = json.loads(b[16:16 + n]); head.pop("strategy"); head.pop("seconds")
print(hashlib.sha256(json.dumps(head, sort_keys=True).encode()).hexdigest(), " header without strategy, seconds")
print(hashlib.sha256(b[16 + n:]).hexdigest(), " values")
PY
"$B/search" match --strategy "$W/s.bps" --deals 40 --seed 7101 --threads 4 --leaf-choice both --out "$W/match.json" > "$W/match.log" 2>&1
python3 - "$W/match.json" > "$O/search_match.stripped" <<'EOF'
import json, re, sys
T = re.compile(r"(elapsed|seconds|_ms|ms_|per_second|time|memory|rss|peak|load|bytes)")
def strip(x):
    if isinstance(x, dict): return {k: strip(v) for k, v in x.items() if not T.search(k)}
    if isinstance(x, list): return [strip(v) for v in x]
    return x
print(json.dumps(strip(json.load(open(sys.argv[1]))), sort_keys=True, indent=0))
EOF
echo "search outputs of $V done"
