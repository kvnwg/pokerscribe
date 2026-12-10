#!/bin/bash
# Row u's speed and exactness (../PROFILE.md, row u): 40 deals of LBR6-fcpa6 and of LBR6-wide-T
# against S, the lab's E spec, on 4 threads, from the binary before u and the binary with it,
# interleaved (old, new, new, old). The deal rows must be the same file byte for byte.
#
#   LAB  a folder with the lab file lab_n.bps and its lab_n.bps.leaf (b_lab/PREREG_N.md)
#   K10  the lab's k10 tables
#   OLD  the search binary before u (252f478b: cargo build --release --locked -p search --bin search)
#   NEW  the search binary with u, built the same way
#   OUT  where the reports go (default: results/u here)
set -euo pipefail
: "${LAB:?}" "${K10:?}" "${OLD:?}" "${NEW:?}"
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$HERE/results/u}
mkdir -p "$OUT"
cd "$LAB"
READ='read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096'
S="search6:lab_n.bps?$READ&mcache=32&leaf=lab_n.bps.leaf&map=1"
R='blueprint:lab_n.bps?read=never-all-in'
# one NAME BINARY [lbr6 options...]: a report, its deal rows, and a line of wall, CPU and peak
# memory in s40.log
one() {
  local name=$1 bin=$2
  shift 2
  python3 "$HERE/runone.py" "$OUT/$name" "$bin" lbr6 --against "$S" --players 6 --deals 40 \
    --first-deal 0 --threads 4 --tables "$K10" --out "$OUT/$name.json" \
    --deal-rows "$OUT/$name.csv" "$@" >> "$OUT/s40.log"
}
one old-f40 "$OLD" --settings fcpa6 --seed 1302201 --play "$R"
one new-f40 "$NEW" --settings fcpa6 --seed 1302201 --play "$R"
one new-wt40 "$NEW" --settings wide-t --seed 1302202
one old-wt40 "$OLD" --settings wide-t --seed 1302202
cmp "$OUT/old-f40.csv" "$OUT/new-f40.csv" && cmp "$OUT/old-wt40.csv" "$OUT/new-wt40.csv" \
  && echo "the deal rows are the same" >> "$OUT/s40.log"
echo done
