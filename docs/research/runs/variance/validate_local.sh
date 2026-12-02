#!/bin/bash
# The validation's local part (README.md, "The validation"): plays the matches of local.json
# with the lab blueprints in $LAB (bp/ six-max, hu/ heads-up, from six_max_lab train), keeps
# each report here in validation/ and the rows in $LAB/validation/, then applies the rules.
set -euo pipefail
cd "$(dirname "$0")/../../../../engine"
LAB=${LAB:?set LAB to the lab folder}
HERE=$(cd ../docs/research/runs/variance && pwd)
mkdir -p "$HERE/validation" "$LAB/validation"
sha256sum "$LAB"/bp/strategy-*.bps "$LAB"/hu/strategy-*.bps | sed "s|$LAB/||" > "$HERE/validation/files.sha256"
python3 - "$HERE/local.json" <<'PY' | while read -r id files lineup stack shared deals seed; do
import json, sys
for m in json.load(open(sys.argv[1]))["matches"]:
    print(m["id"], ",".join(m["files"]), m["lineup"], m["stack_bb"],
          "on" if m["shared"] else "off", m["deals"], m["seed"])
PY
  paths=$(echo "$files" | tr ',' '\n' | sed "s|^|$LAB/|" | paste -sd,)
  ./target/release/examples/six_max_lab match --files "$paths" --lineup "$lineup" \
    --stack-bb "$stack" --shared-randomness "$shared" --deals "$deals" --seed "$seed" --threads 4 \
    --out "$LAB/validation/$id.json" --rows "$LAB/validation/$id.bin" 2> "$HERE/validation/$id.log"
  cp "$LAB/validation/$id.json" "$HERE/validation/$id.json"
  echo "done $id"
done
cd "$HERE"
python3 validate.py local.json "$LAB/validation" > validation/result.md || true
cat validation/result.md
