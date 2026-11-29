#!/usr/bin/env bash
# Try the vision engine on the demo picture: reads it, writes the diagnostic report and
# opens it. Works from any folder. Runs ./setup_mac.sh first if PokerScribe isn't set up.
#
#     ./vision/try_vision.sh [picture.png]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
PICTURE="${1:-$ROOT/app/assets/demo/demo_flop.png}"
case "$PICTURE" in /*) ;; *) PICTURE="$(pwd)/$PICTURE" ;; esac

if [ ! -x "$ROOT/.venv/bin/python" ]; then
  echo "PokerScribe isn't set up yet: running setup_mac.sh (a few minutes the first time)."
  "$ROOT/setup_mac.sh"
fi
PY="$ROOT/.venv/bin/python"
export PYTHONPATH="$ROOT:$HERE"

echo "Reading $PICTURE"
"$PY" -m pokerscribe_vision read "$PICTURE" --no-text > "$HERE/last_read.json"
"$PY" - "$HERE/last_read.json" <<'EOF'
import json, sys
f = json.load(open(sys.argv[1]))
if f["errors"]:
    print("Errors:", *f["errors"], sep="\n  ")
for d in f["detections"]:
    if d["type"] in ("player_picture", "seat"):
        continue
    v = d["value"] if d["value"] is not None else f"unknown (guess {d.get('guess')})"
    seat = f"seat {d['seat']} " if d["seat"] is not None else ""
    print(f"  {seat}{d['type']}: {v}  ({d['confidence']:.2f})")
print(f"Took {1000 * f['timings']['total']:.0f} ms. Checks {'passed' if f['valid'] else 'FAILED'}.")
EOF

"$PY" -m pokerscribe_vision diagnose "$PICTURE" --out "$HERE/report" > /dev/null
echo "Report: $HERE/report/report.html"
if command -v open >/dev/null 2>&1; then
  open "$HERE/report/report.html"
fi
