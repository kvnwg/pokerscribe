#!/bin/bash
# The profile of `search lbr6` against the searcher (../PROFILE.md), at $0 in a container.
#
#   LAB     a folder with the lab file lab_n.bps and its lab_n.bps.leaf and lab_n.bps.pfleaf
#           (b_lab/PREREG_N.md and PREREG_PF.md, the sha256s there)
#   K10     the lab's k10 tables
#   ENGINE  the search binary (cargo build --release --locked -p search --bin search)
#   FP      optional: the same with frame pointers, for the call graph (as ENGINE, with
#           RUSTFLAGS="-C force-frame-pointers=yes" CARGO_PROFILE_RELEASE_DEBUG=line-tables-only)
#   PERF    optional: perf, for the call graph (with FP)
#   OUT     where the reports go (default: here)
#
# Series 1: the dry run's C (S_pf), 1 and 6 deals of LBR6-wide-T and 6 of fcpa6, at mcache=32
# and 4096 (start-up, and the multiway cache's effect). Series 2: S (the lab's E spec), 40
# deals of each exploiter against S and against the blueprint R on 4 threads, wide-T against
# S under perf when FP and PERF are given. Every report's deal rows are the same on any number
# of threads and with either binary.
set -euo pipefail
: "${LAB:?}" "${K10:?}" "${ENGINE:?}"
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$HERE/results}
mkdir -p "$OUT"
cd "$LAB"
READ='read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096'
S="search6:lab_n.bps?$READ&mcache=32&leaf=lab_n.bps.leaf&map=1"
SPF() { echo "search6:lab_n.bps?$READ&mcache=$1&leaf=lab_n.bps.leaf&map=1&preflop=two"; }
R='blueprint:lab_n.bps?read=never-all-in'
WT=(--settings wide-t --seed 1302202)
F=(--settings fcpa6 --seed 1302201 --play "$R")

# one NAME BINARY THREADS DEALS AGAINST [lbr6 options...]: a report, its deal rows, and a line
# of wall, CPU and peak memory in cpu.jsonl
one() {
  local name=$1 bin=$2 threads=$3 deals=$4 against=$5
  shift 5
  python3 "$HERE/runone.py" "$OUT/$name" "$bin" lbr6 --against "$against" --players 6 \
    --deals "$deals" --first-deal 0 --threads "$threads" --tables "$K10" \
    --out "$OUT/$name.json" --deal-rows "$OUT/$name.csv" "$@" >> "$OUT/cpu.jsonl"
}

one wt-d1-m32 "$ENGINE" 1 1 "$(SPF 32)" "${WT[@]}"
one wt-d6-m32 "$ENGINE" 1 6 "$(SPF 32)" "${WT[@]}"
one wt-d6-m4096 "$ENGINE" 1 6 "$(SPF 4096)" "${WT[@]}"
one f-d6-m32 "$ENGINE" 1 6 "$(SPF 32)" "${F[@]}"
one f-d6-m4096 "$ENGINE" 1 6 "$(SPF 4096)" "${F[@]}"

if [ -n "${FP:-}" ] && [ -n "${PERF:-}" ]; then
  "$PERF" record -F 49 -g -o "$OUT/wt40.perf.data" -- \
    python3 "$HERE/runone.py" "$OUT/wt40" "$FP" lbr6 --against "$S" --players 6 --deals 40 \
    --first-deal 0 --threads 4 --tables "$K10" --out "$OUT/wt40.json" \
    --deal-rows "$OUT/wt40.csv" "${WT[@]}" >> "$OUT/cpu.jsonl"
  "$PERF" report -i "$OUT/wt40.perf.data" --children --stdio -g none --percent-limit 1.5 \
    --sort symbol > "$OUT/wt40.children.txt"
else
  one wt40 "$ENGINE" 4 40 "$S" "${WT[@]}"
fi
one f40 "$ENGINE" 4 40 "$S" "${F[@]}"
one wt40r "$ENGINE" 4 40 "$R" "${WT[@]}"
one f40r "$ENGINE" 4 40 "$R" "${F[@]}"
echo done
