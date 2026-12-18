#!/bin/bash
# AIVAT for limp menus: the exploratory repeat (EXPLORE.md), after the verdict, at $0.
#
#   LAB=/path/to/lab bash explore.sh   # 12 agreement matches, reports in explore/
#
# Stops if either frozen estimator file differs from limps.json or a lab file differs from
# files.sha256. A match whose report is there is never played again. No rows are kept.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../../../.." && pwd)
ENGINE=$REPO/engine
LAB=${LAB:?set LAB to the lab folder}
BIN=$ENGINE/target/release/examples/six_max_lab
OUT=$HERE/explore
mkdir -p "$OUT"

python3 - "$HERE/limps.json" "$ENGINE" <<'PY'
import hashlib, json, sys
want = json.load(open(sys.argv[1]))["estimator"]
for path, sha in want.items():
    got = hashlib.sha256(open(f"{sys.argv[2]}/../{path}", "rb").read()).hexdigest()
    if got != sha:
        sys.exit(f"STOP: {path} is {got}, not {sha}")
PY
(cd "$LAB" && sha256sum --quiet -c "$HERE/files.sha256") || { echo "STOP: a lab file differs"; exit 2; }
(cd "$ENGINE" && cargo build --release -q -p blueprint --example six_max_lab)
echo "{\"commit\":\"$(git -C "$REPO" rev-parse HEAD)\",\"binary_sha256\":\"$(sha256sum "$BIN" | cut -c1-64)\",\"started\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/runs.jsonl"

declare -A BASE=([S]=1300981 [M]=1300985 [E]=1300989)
for round in 0 1 2 3; do
  for arm in S M E; do
    seed=$((BASE[$arm] + round))
    shared=$([ $((round % 2)) = 0 ] && echo off || echo on)
    id=$arm-R$((round + 1))
    if [ -f "$OUT/$id.json" ]; then echo "played $id"; continue; fi
    "$BIN" match --files "$LAB/$arm/strategy-4000000.bps,$LAB/$arm/strategy-16000000.bps" \
      --lineup 1,0,0,0,0,0 --stack-bb 100 --shared-randomness "$shared" --deals 1000000 \
      --seed "$seed" --threads 4 --out "$OUT/$id.json.part" 2> "$OUT/$id.log"
    mv "$OUT/$id.json.part" "$OUT/$id.json"
    echo "done $id"
  done
done
