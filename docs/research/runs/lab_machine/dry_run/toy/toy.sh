#!/bin/bash
# The dry run's script (../rehearse.py): it plays no poker. The same command goes on after a stop.
#   build  a program of the engine     rows  20 rows, one after the other     fails  one row, then an error     slow  never ends     read  python3 with numpy reads the rows
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); mkdir -p "$OUT/rows"; cd "$OUT"
say() { echo "$(date -u +%T) $*" | tee -a steps.txt; }
build() { (cd "$ROOT/engine" && CARGO_TARGET_DIR="$OUT/target" cargo build --release --locked -p abstraction --bin abstraction-build) 2> build.log; "$OUT/target/release/abstraction-build" --help > /dev/null 2>&1 || true; say "built by ${MACHINE:-?}"; }
rows() { local i; [ -x "$OUT/target/release/abstraction-build" ]; [ -s "$FILE" ] && ls "$TABLES"/*.abs > /dev/null
  for i in $(seq 1 20); do [ -s rows/$i.csv ] && continue; sleep "${PAUSE:-0.5}"; echo "$i,$T" > rows/$i.csv.part; mv rows/$i.csv.part rows/$i.csv; echo "$i ${MACHINE:-?}" >> who.log; [ "${BREAK:-}" != "$i" ] || { echo "told to break at row $i" >&2; exit 1; }; done; say "rows by ${MACHINE:-?}"; }
fails() { echo 1 > rows/of-fails.csv; echo "this is why" >&2; exit 3; }
slow() { echo 1 > rows/of-slow.csv; sleep 600; }
read_() { python3 "$D/read.py" rows > page.txt.part; mv page.txt.part page.txt; }
for s in "$@"; do [ "$s" = read ] && s=read_; $s; done
