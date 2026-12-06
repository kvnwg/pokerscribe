#!/usr/bin/env bash
# (b)'s merge from this folder's shards (README.md, "Files"), with tools/shards.py at 4add526, the
# commit PREREG_N.md fixes. From the repository root at 4add526 (a worktree):
#
#   bash docs/research/runs/s1b/b_lab/results_n/merge.sh OUT_DIR
#
# Writes OUT_DIR/er.json, e.json, a.json and t.json; they equal this folder's files byte for byte.
set -euo pipefail
R=$(cd "$(dirname "$0")" && pwd)
OUT=$1
mkdir -p "$OUT/x"
tar -xJf "$R/shards.tar.xz" -C "$OUT/x"
S=$OUT/x/shards
python3 -I tools/shards.py lbr6 --rows "$S"/er-*.csv --reports "$S"/er-*.json > "$OUT/er.json"
python3 -I tools/shards.py lbr6 --rows "$S"/es-*.csv --reports "$S"/es-*.json --minus "$S"/er-*.csv > "$OUT/e.json"
python3 -I tools/shards.py arena --rows "$S"/a-*.rows --lines "$S"/a-*.out > "$OUT/a.json"
python3 -I tools/shards.py tables "$S"/t-*.json > "$OUT/t.json"
rm -r "$OUT/x"
