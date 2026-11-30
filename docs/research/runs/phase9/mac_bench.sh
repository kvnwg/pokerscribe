#!/bin/bash
# V's bench at 200 big blinds on Kevin's Mac (README.md, section 9, item 7; MAC_BENCH.md):
# the search with an untrained F at the flop's leaves, in each of F's two sizes, O2's 200
# hands on seed 7581 and 4 threads, against the blueprint. Speed doesn't depend on the
# weights, so an untrained network times V before one is trained. Offline, our own agents.
#
#   docs/research/runs/phase9/mac_bench.sh [STRATEGY] [TABLES] [OUT]
#
# Defaults: ~/phase6/run1/strategy-512000000.bps, ~/abstraction/k200, ~/phase9-mac-bench.
set -euo pipefail
S=${1:-$HOME/phase6/run1/strategy-512000000.bps}
T=${2:-$HOME/abstraction/k200}
OUT=${3:-$HOME/phase9-mac-bench}
HANDS=${HANDS:-200}          # O2's 200; fewer only to try the script
# The peak memory: bench reports it on Linux (peak_resident_bytes); on macOS /usr/bin/time -l
# prints it ("maximum resident set size", bytes).
if [ "$(uname)" = Darwin ]; then TIME="/usr/bin/time -l"; else TIME=""; fi
ROOT=$(cd "$(dirname "$0")/../../../.." && pwd)
ls -l "$S" > /dev/null
ls "$T" > /dev/null
(cd "$ROOT/engine" && cargo build --release --locked --bin search)
B=$ROOT/engine/target/release/search
mkdir -p "$OUT"
for size in S M; do
  case $size in
    S) hidden=512,512,512,512 ;;
    M) hidden=1024,1024,1024,1024,1024,1024 ;;
  esac
  [ -f "$OUT/f-$size.psvnet" ] || "$B" netfile --kind flop_end --hidden "$hidden" --seed 1 --out "$OUT/f-$size.psvnet"
  echo "$(date -u +%FT%TZ) bench $size"
  $TIME "$B" bench --strategy "$S" --tables "$T" --hands "$HANDS" --seed 7581 --threads 4 \
    --leaf-choice both --leaf-source fnet --value-net "$OUT/f-$size.psvnet" \
    --out "$OUT/bench-$size.json" > "$OUT/bench-$size.log" 2> "$OUT/time-$size.txt"
  tail -2 "$OUT/time-$size.txt"
done
python3 - "$OUT" <<'EOF'
import json, re, sys, pathlib
out = pathlib.Path(sys.argv[1])
rows = []
for size in ("S", "M"):
    b = json.loads((out / f"bench-{size}.json").read_text())
    t = (out / f"time-{size}.txt").read_text()
    mac = re.search(r"(\d+)\s+maximum resident set size", t)
    own = b.get("peak_resident_bytes")
    peak = int(mac.group(1)) / 1e9 if mac else own / 1e9 if own else float("nan")
    row = {"size": size, "hands": b["hands"], "seconds": b["seconds"], "peak_gb": peak}
    for s in ("flop", "turn", "river"):
        x = b.get(s) or {}
        if x.get("decisions"):
            row[s] = {k: x[k] for k in ("decisions", "decision_ms_p50", "decision_ms_p95", "decision_ms_max",
                                        "mean_iterations")}
    rows.append(row)
(out / "summary.json").write_text(json.dumps(rows, indent=1))
for r in rows:
    print(f"F {r['size']}: {r['hands']} hands in {r['seconds']:.0f} s, peak {r['peak_gb']:.2f} GB")
    for s in ("flop", "turn", "river"):
        if s in r:
            x = r[s]
            print(f"  {s}: {x['decisions']} decisions, p50 {x['decision_ms_p50']:.0f} ms, "
                  f"p95 {x['decision_ms_p95']:.0f} ms, max {x['decision_ms_max']:.0f} ms")
print(f"summary: {out / 'summary.json'}")
EOF
