#!/bin/bash
# One free machine's share of a plan's rows, $0 (README.md, section 2). 4 cores, 15 GB of memory, 10 GB of disk. From the repository's root:
#   SHARE=3/10 bash docs/research/runs/lab_machine/search/free.sh        machine 3 of 10, attackers.json. The same command goes on after a stop. Nothing else runs beside it.
# First big-tree's small file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=). It never goes into a repository.
# PLAN=plan.json: the other plan. For it second_FILE, second_CARDS, stranger_FILE, stranger_CARDS and BOT must be set too, as search.sh reads them.
# The rows are packed UNREAD into rows/: commit that folder. Every machine plays other pieces, so all of them together are the plan's rows, once each.
set -euo pipefail
export SHARE=${SHARE:?SHARE=3/10 is machine 3 of 10}
H=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$H/../../../../.." && pwd); P=${PLAN:-attackers.json}; L=${L:-$HOME/search-lab}; NAME=${P%.json}-${SHARE/\//-of-}
export FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps} CARDS=${BIG_CARDS:-$L/k200} OUT=$L/$NAME PIECE=256 WIDE_PIECE=64
mkdir -p "$OUT"
[ "$(sha256sum "$FILE" | cut -c1-8)" = "${BIG_SHA:-05a2ae68}" ] || { echo "$FILE isn't big-tree's small file"; exit 1; }
if [ -z "${FORKS:-}" ]; then
  (cd "$ROOT/engine" && cargo build --release --locked -p abstraction && cargo build --release --locked -p exam --example forks)
  export FORKS=$ROOT/engine/target/release/examples/forks
fi
[ -s "$CARDS/flop.abs" ] || "$ROOT/engine/target/release/abstraction-build" build --out "$CARDS" --buckets 200 --threads 4
python3 - "$H/$P" > "$OUT/plan.sh" << 'EOF'
import json, shlex, sys
p = json.load(open(sys.argv[1]))
print(*(f"export {k}={shlex.quote(p['env'][k])}" for k in ("SEARCH", "HANDS", "WHOLE_FROM", "SEED", "PLAYERS")), sep="\n")
print(*(f'bash "$H/search.sh" {s["run"]}' for s in p["steps"] if s["run"].startswith("play ")), sep="\n")
EOF
source "$OUT/plan.sh"
TO=${TO:-$H/rows}; mkdir -p "$TO"; (cd "$OUT" && tar czf "$TO/$NAME.tar.gz" rows/*.jsonl steps.txt)
echo "DONE, unread: commit $TO/$NAME.tar.gz"
