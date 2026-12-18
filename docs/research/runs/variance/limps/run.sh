#!/bin/bash
# AIVAT for limp menus (PREREG.md): the lab's part, in two steps, both at $0 in one container.
#
#   LAB=/path/to/lab bash run.sh train   # trains arms S, M and E, writes train/ and files.sha256
#   LAB=/path/to/lab bash run.sh play    # the matches, the limp counts, the timing, then the rules
#
# `train` is run, and files.sha256 committed, before `play` plays any hand. Both steps stop if
# either frozen estimator file differs from limps.json; `play` also stops if a lab file differs
# from files.sha256. A step whose output is there is skipped, so a crashed step can be run again;
# a match that finished is never played again. Big files (strategy files, rows) stay in $LAB.
#
# The dry run (DRY=1 DRY_OUT=DIR, `play` only, on any lab with the arms' files): the same steps
# with every match, count and timing at 2,000 deals on seed 1, the plans and every output in DIR,
# and no files.sha256 check. It tests the script; nothing of it is a result.
set -euo pipefail
STEP=${1:?train or play}
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../../../.." && pwd)
ENGINE=$REPO/engine
LAB=${LAB:?set LAB to the lab folder}
BIN=$ENGINE/target/release/examples/six_max_lab
DRY=${DRY:-0}
OUT=$HERE
if [ "$DRY" = 1 ]; then
  [ "$STEP" = play ] || { echo "STOP: the dry run is for the play step"; exit 2; }
  OUT=${DRY_OUT:?set DRY_OUT for the dry run}
  mkdir -p "$OUT"
  python3 - "$HERE" "$OUT" <<'PY'
import json, sys
here, out = sys.argv[1], sys.argv[2]
top = json.load(open(f"{here}/limps.json"))
top["timing"]["deals"] = top["coverage"]["deals"] = 2000
top["timing"]["seeds"] = {a: 1 for a in top["timing"]["seeds"]}
for kind in ("agreement", "identical"):
    top["coverage"][kind]["seeds"] = {a: 1 for a in top["coverage"][kind]["seeds"]}
json.dump(top, open(f"{out}/limps.json", "w"), indent=1)
for arm in "SME":
    plan = json.load(open(f"{here}/plan-{arm}.json"))
    for m in plan["matches"]:
        m["deals"], m["seed"] = 2000, 1
    json.dump(plan, open(f"{out}/plan-{arm}.json", "w"), indent=1)
PY
fi
want() { python3 -c "import json,sys; p=json.load(open('$OUT/limps.json')); print(eval(sys.argv[1]))" "$1"; }

# The estimator as frozen (ROADMAP.md, S0.1, "AIVAT approved").
for f in engine/crates/arena/src/aivat.rs engine/crates/arena/src/luck.rs; do
  got=$(sha256sum "$REPO/$f" | cut -c1-64)
  [ "$got" = "$(want "p['estimator']['$f']")" ] || { echo "STOP: $f is $got, not the frozen estimator"; exit 2; }
done
(cd "$ENGINE" && cargo build --release -p blueprint --example six_max_lab 2>&1 | tail -1)
mkdir -p "$OUT/train" "$OUT/validation" "$OUT/coverage" "$OUT/timing"

if [ "$STEP" = train ]; then
  stages=$(want "','.join(str(s) for s in p['training']['stages'])")
  threads=$(want "p['training']['threads']")
  for arm in S M E; do
    last=$LAB/$arm/strategy-$(want "p['training']['stages'][-1]").bps
    if [ -f "$last" ]; then echo "trained $arm"; continue; fi
    menu=$(want "p['arms']['$arm']['menu']")
    seed=$(want "p['arms']['$arm']['train_seed']")
    echo "{\"arm\":\"$arm\",\"menu\":\"$menu\",\"seed\":$seed,\"threads\":$threads,\"commit\":\"$(git -C "$REPO" rev-parse HEAD)\",\"binary_sha256\":\"$(sha256sum "$BIN" | cut -c1-64)\",\"started\":\"$(date -u +%FT%TZ)\"}" > "$HERE/train/$arm.log"
    "$BIN" train --out "$LAB/$arm" --menu "$menu" --stages "$stages" --threads "$threads" \
      --seed "$seed" --players 6 --stack-bb 100 >> "$HERE/train/$arm.log"
    cp "$LAB/$arm/lab.json" "$HERE/train/$arm-lab.json"
  done
  (cd "$LAB" && sha256sum S/*.bps M/*.bps E/*.bps S/lab.json M/lab.json E/lab.json) > "$HERE/files.sha256"
  cat "$HERE/files.sha256"
  exit 0
fi

[ "$STEP" = play ] || { echo "STOP: the step is train or play"; exit 2; }
ROWS=$LAB/validation
if [ "$DRY" = 1 ]; then
  ROWS=$OUT/rows
else
  (cd "$LAB" && sha256sum --quiet -c "$HERE/files.sha256") || { echo "STOP: a lab file differs from files.sha256"; exit 2; }
fi
mkdir -p "$ROWS"
echo "{\"commit\":\"$(git -C "$REPO" rev-parse HEAD)\",\"binary_sha256\":\"$(sha256sum "$BIN" | cut -c1-64)\",\"started\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/validation/runs.jsonl"

# The matches, arm by arm (plan-S.json, plan-M.json, plan-E.json).
for arm in S M E; do
  python3 - "$OUT/plan-$arm.json" <<'PY' | while read -r id files lineup stack shared deals seed; do
import json, sys
for m in json.load(open(sys.argv[1]))["matches"]:
    print(m["id"], ",".join(m["files"]), m["lineup"], m["stack_bb"],
          "on" if m["shared"] else "off", m["deals"], m["seed"])
PY
    if [ -f "$OUT/validation/$id.json" ]; then echo "played $id"; continue; fi
    paths=$(echo "$files" | tr ',' '\n' | sed "s|^|$LAB/|" | paste -sd,)
    "$BIN" match --files "$paths" --lineup "$lineup" --stack-bb "$stack" \
      --shared-randomness "$shared" --deals "$deals" --seed "$seed" --threads 4 \
      --out "$ROWS/$id.json.part" --rows "$ROWS/$id.bin" 2> "$OUT/validation/$id.log"
    mv "$ROWS/$id.json.part" "$ROWS/$id.json"
    cp "$ROWS/$id.json" "$OUT/validation/$id.json"
    echo "done $id"
  done
done

# The limp counts (no AIVAT, no score changed): does each lineup reach the limp situations?
deals=$(want "p['coverage']['deals']")
for arm in S M E; do
  for kind in agreement identical; do
    out=$OUT/coverage/$arm-$kind.json
    [ -f "$out" ] && continue
    files=$(want "','.join('$LAB/$arm/' + f for f in p['coverage']['$kind']['files'])")
    "$BIN" coverage --files "$files" --lineup "$(want "p['coverage']['$kind']['lineup']")" \
      --deals "$deals" --seed "$(want "p['coverage']['$kind']['seeds']['$arm']")" \
      --threads "$(want "p['coverage']['threads']")" --stack-bb 100 > "$out.part"
    mv "$out.part" "$out"
  done
done

# What AIVAT costs: the same match with AIVAT on, then off (nothing else running).
deals=$(want "p['timing']['deals']")
for arm in S M E; do
  files=$(want "','.join('$LAB/$arm/' + f for f in p['timing']['files'])")
  seed=$(want "p['timing']['seeds']['$arm']")
  for aivat in on off; do
    out=$OUT/timing/$arm-$aivat.log
    [ -f "$out" ] && continue
    "$BIN" match --aivat "$aivat" --files "$files" --lineup "$(want "p['timing']['lineup']")" \
      --deals "$deals" --seed "$seed" --threads "$(want "p['timing']['threads']")" --stack-bb 100 \
      --out "$OUT/timing/$arm-$aivat.json" 2> "$out.part"
    mv "$out.part" "$out"
  done
done

# The rules (validate.py, unchanged since the validation of 2 Dec 2026), arm by arm, then the
# figures reported beside them.
for arm in S M E; do
  python3 "$HERE/../validate.py" "$OUT/plan-$arm.json" "$ROWS" > "$OUT/result-$arm.md" || true
  cat "$OUT/result-$arm.md"
done
LIMPS_OUT=$OUT python3 "$HERE/summarize.py" "$ROWS" > "$OUT/summary.md"
cat "$OUT/summary.md"
