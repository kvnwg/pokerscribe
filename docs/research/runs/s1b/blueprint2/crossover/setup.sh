#!/bin/bash
# What a container needs before part.sh, from a checkout of this branch at the repository's root.
# $0. Idempotent: a step that is done is skipped. Each step checks its sha256 against plan.json
# and stops on any difference.
#
#   bash docs/research/runs/s1b/blueprint2/crossover/setup.sh
#
# Steps: the blueprint, lbr6 and abstraction-build binaries and the Python bindings (built from
# engine/ at this commit; the builds are reproducible, so their sha256 match plan.json's), the
# k10 tables (built, about 45 s), treys, and a check that the bindings load.
set -euo pipefail
REPO="$(pwd)"
W="$REPO/docs/research/runs/s1b/blueprint2/crossover"
XO=${XO:-/root/xo}
K10=${K10:-/root/abstraction/k10}
want() { python3 -c "import json,sys; p=json.load(open('$W/plan.json')); print(eval(sys.argv[1]))" "$1"; }
check() { local got; got="$(sha256sum "$1" | cut -c1-64)"; [ "$got" = "$2" ] || { echo "STOP: $1 is $got, not $2"; exit 2; }; }
[ -f "$W/plan.json" ] || { echo "STOP: run from the repository's root"; exit 2; }
mkdir -p "$XO/bin" "$XO/pe" "$(dirname "$K10")"

if [ ! -x "$XO/bin/blueprint" ] || [ ! -x "$XO/bin/lbr6" ] || [ ! -f "$XO/pe/pokerscribe_engine.abi3.so" ]; then
  (cd "$REPO/engine" && cargo build --release --locked -p blueprint -p lbr6 -p abstraction --bins \
     && PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release --locked -p py --features python)
  cp "$REPO/engine/target/release/blueprint" "$REPO/engine/target/release/lbr6" "$XO/bin/"
  cp "$REPO/engine/target/release/libpokerscribe_engine.so" "$XO/pe/pokerscribe_engine.abi3.so"
fi
check "$XO/bin/blueprint" "$(want "p['binaries_sha256']['blueprint']")"
check "$XO/bin/lbr6" "$(want "p['binaries_sha256']['lbr6']")"
check "$XO/pe/pokerscribe_engine.abi3.so" "$(want "p['binaries_sha256']['bindings']")"

if [ ! -f "$K10/river.abs" ] || [ ! -f "$K10/turn.abs" ] || [ ! -f "$K10/flop.abs" ]; then
  "$REPO/engine/target/release/abstraction-build" build --out "$K10" --buckets 10
fi
for s in river turn flop; do check "$K10/$s.abs" "$(want "p['k10_sha256']['$s']")"; done

python3 -c "import treys" 2>/dev/null || pip install -q treys
PYTHONPATH="$XO/pe" python3 -c "import pokerscribe_engine, treys"
echo "setup ok: $XO/bin, $XO/pe, $K10"
