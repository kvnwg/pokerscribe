#!/usr/bin/env bash
# A4 (IDEAS.md): the measurements of README.md in this folder, as they were run in the Linux
# container (4 cores, 15 GB, no swap; root, for the cgroup and drop_caches). Each step writes
# its output under $OUT. The stand-in files are made here (none of the real ones is in the
# container): see README.md, "The stand-ins".
#
#   BEFORE=dir/of/main's/binaries AFTER=engine/target/release K200=path/to/k200 \
#   WORK=path/to/work OUT=docs/research/runs/a4/results bash run.sh STEP...
#
# Steps: standins, identity, leaf16, f16, mark2, mark3, python.
set -euo pipefail
: "${BEFORE:?main's search and blueprint}" "${AFTER:?this branch's target/release}"
: "${K200:?the k200 bucket tables}" "${WORK:?a folder with room for 40 GB}" "${OUT:?results}"
HERE=$(cd "$(dirname "$0")" && pwd)
HU=$WORK/hu/run/strategy-16000000.bps          # the 200bb heads-up stand-in (trained briefly)
SIX=$WORK/six/strategy-standin.bps            # the six-lean 100bb stand-in (made-up numbers)
M2="--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001"
MODICUM="--leaf-choice opponent --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001"
CAP="python3 $HERE/capped.py"
mkdir -p "$OUT"
# A cold start: no page of any file in the page cache.
cold() { sync; echo 3 > /proc/sys/vm/drop_caches; }

# Two reports are the same but for timing and memory (`seconds`, `hands_per_second`, any
# `..._ms_...`, the memory figures, and a mapped run's `load` and `resident_now`).
same_report() { python3 -c 'import json,sys
def timing(k):
    return k in ("seconds", "hands_per_second", "load", "resident_now", "peak_resident_bytes",
                 "leaf_value_bytes") or "ms" in k.split("_")
def drop(x):
    if isinstance(x, dict):
        return {k: drop(v) for k, v in x.items() if not timing(k)}
    return [drop(v) for v in x] if isinstance(x, list) else x
a, b = (drop(json.load(open(p))) for p in sys.argv[1:3])
sys.exit(0 if a == b else "the reports differ")' "$@"; }

for step in "$@"; do case $step in
standins)
  # The heads-up stand-in: the Phase 6 game (200bb, rich, k200), 16M iterations on 4 threads.
  mkdir -p "$WORK/hu"
  sed "s|/opt/pscloud/bundle/files/k200|$K200|" "$HERE/hu_spec.json" > "$WORK/hu/spec.json"
  (cd "$WORK/hu" && "$BEFORE/blueprint" train --spec spec.json --dir run --until 16000000 --every-minutes 10)
  # Its 7-lane leaf tables, 100,000 deals (Phase 7: 16M), seed 7: 9.7 GB.
  "$AFTER/search" leaf --strategy "$HU" --tables "$K200" --deals 100000 --seed 7 --lanes 7 \
    > "$OUT/leaf7.json" 2> "$OUT/leaf7.log"
  # The six-lean stand-in: Phase 8's game, the 1,024M file's size to the byte (5.88 GB).
  mkdir -p "$WORK/six"
  "$AFTER/examples/standin_strategy" --spec "$HERE/../phase8/trainer.json" --tables "$K200" \
    --out "$SIX" > "$OUT/six_standin.json"
  ;;
identity)
  # The heads-up blueprint: every answer of 4,000 self-play hands, read and mapped.
  for m in off on; do
    "$AFTER/examples/play_bench" --strategy "$HU" --tables "$K200" --map $m --hands 4000 --seed 1 \
      > "$OUT/play-hu-$m.json"
  done
  # LBR on main's binary (read) and on this branch's (mapped): the same deals, the same result.
  "$BEFORE/blueprint" lbr --strategy "$HU" --tables "$K200" --settings fcpa14 --hands 300 --seed 11 \
    > "$OUT/lbr-before.json"
  "$AFTER/blueprint" lbr --strategy "$HU" --tables "$K200" --settings fcpa14 --hands 300 --seed 11 \
    --map on > "$OUT/lbr-after-map.json"
  # The six-lean stand-in: play_bench read and mapped; table-match on main (read) and here (mapped).
  for m in off on; do
    "$AFTER/examples/play_bench" --strategy "$SIX" --tables "$K200" --map $m --hands 4000 --seed 1 \
      > "$OUT/play-six-$m.json"
  done
  "$BEFORE/blueprint" table-match --strategies "$SIX,$SIX" --deals 400 --seed 3 --tables "$K200" \
    --out "$OUT/table-match-before-report.json" > "$OUT/table-match-before.json"
  "$AFTER/blueprint" table-match --strategies "$SIX,$SIX" --deals 400 --seed 3 --tables "$K200" \
    --map on --out "$OUT/table-match-after-map-report.json" > "$OUT/table-match-after-map.json"
  same_report "$OUT/table-match-before-report.json" "$OUT/table-match-after-map-report.json"
  # The search agent on the 7-lane tables, Modicum's choice: every answer of 12 hands through
  # `search serve`, main (read) and this branch (read, then mapped).
  python3 "$HERE/serve_driver.py" --hands 12 --seed 1 --out "$OUT/serve7-before.jsonl" \
    --times "$OUT/serve7-before-ms.json" \
    -- "$BEFORE/search" serve --strategy "$HU" --tables "$K200" $MODICUM --threads 4
  python3 "$HERE/serve_driver.py" --hands 12 --seed 1 --out "$OUT/serve7-after-read.jsonl" \
    --times "$OUT/serve7-after-read-ms.json" \
    -- "$AFTER/search" serve --strategy "$HU" --tables "$K200" $MODICUM --threads 4
  python3 "$HERE/serve_driver.py" --hands 12 --seed 1 --out "$OUT/serve7-after-map.jsonl" \
    --times "$OUT/serve7-after-map-ms.json" \
    -- "$AFTER/search" serve --strategy "$HU" --tables "$K200" $MODICUM --threads 4 --map on
  cmp "$OUT/serve7-before.jsonl" "$OUT/serve7-after-read.jsonl"
  cmp "$OUT/serve7-before.jsonl" "$OUT/serve7-after-map.jsonl"
  ;;
leaf16)
  # The 16-lane stand-in from the 7-lane tables (22.2 GB), then the 7-lane file goes.
  mv "$HU.leaf" "$HU.leaf7"
  "$AFTER/examples/widen_leaf" --from "$HU.leaf7" --out "$HU.leaf" > "$OUT/widen.json"
  ;;
f16)
  # Both choosing on the 16-lane tables held in f16 (11.1 GB: read fits here, f32 doesn't):
  # main's bench (read) and this branch's (mapped), the same hands.
  "$BEFORE/search" bench --strategy "$HU" --tables "$K200" $M2 --leaf-values f16 --hands 8 \
    --seed 7581 --threads 4 --out "$OUT/bench16-f16-before.json" > /dev/null
  "$AFTER/search" bench --strategy "$HU" --tables "$K200" $M2 --leaf-values f16 --hands 8 \
    --seed 7581 --threads 4 --map on --out "$OUT/bench16-f16-after-map.json" > /dev/null
  same_report "$OUT/bench16-f16-before.json" "$OUT/bench16-f16-after-map.json"
  ;;
mark2)
  # Mark 2 (the gate agent's settings, f32, 16 lanes, both choosing) under an 8 GB cap: read
  # (as main does) is stopped by the cap while loading; mapped, the bench cold and warm, and
  # every answer of 8 hands through `search serve`, cold and warm.
  cold; $CAP --limit-gb 8 --out "$OUT/mark2-read-cap8.stats" -- \
    "$AFTER/search" bench --strategy "$HU" --tables "$K200" $M2 --hands 20 --seed 7581 --threads 4 \
    > "$OUT/mark2-read-cap8.json" || true
  cold; $CAP --limit-gb 8 --out "$OUT/mark2-bench-cold.stats" -- \
    "$AFTER/search" bench --strategy "$HU" --tables "$K200" $M2 --hands 20 --seed 7581 --threads 4 \
    --map on --out "$OUT/mark2-bench-cold.json" > /dev/null
  $CAP --limit-gb 8 --out "$OUT/mark2-bench-warm.stats" -- \
    "$AFTER/search" bench --strategy "$HU" --tables "$K200" $M2 --hands 20 --seed 7581 --threads 4 \
    --map on --out "$OUT/mark2-bench-warm.json" > /dev/null
  cold; $CAP --limit-gb 8 --out "$OUT/mark2-serve-cold.stats" -- \
    python3 "$HERE/serve_driver.py" --hands 8 --seed 1 --out "$OUT/mark2-serve-cold.jsonl" \
    --times "$OUT/mark2-serve-cold-ms.json" \
    -- "$AFTER/search" serve --strategy "$HU" --tables "$K200" $M2 --threads 4 --map on
  $CAP --limit-gb 8 --out "$OUT/mark2-serve-warm.stats" -- \
    python3 "$HERE/serve_driver.py" --hands 8 --seed 1 --out "$OUT/mark2-serve-warm.jsonl" \
    --times "$OUT/mark2-serve-warm-ms.json" \
    -- "$AFTER/search" serve --strategy "$HU" --tables "$K200" $M2 --threads 4 --map on
  cmp "$OUT/mark2-serve-cold.jsonl" "$OUT/mark2-serve-warm.jsonl"
  # Tighter: the bench mapped under a 4 GB cap, cold.
  cold; $CAP --limit-gb 4 --out "$OUT/mark2-bench-cap4-cold.stats" -- \
    "$AFTER/search" bench --strategy "$HU" --tables "$K200" $M2 --hands 20 --seed 7581 --threads 4 \
    --map on --out "$OUT/mark2-bench-cap4-cold.json" > /dev/null
  ;;
mark3)
  # Mark 3 (the six-lean 1,024M file's game and size, made-up numbers) under caps of 8, 4
  # and 2 GB: play_bench read and mapped, cold and warm; the fingerprints must all match.
  # Cold: the page cache emptied first, and the file's pages dropped again once it has
  # opened (`--evict on`: on Linux the check at open leaves the file in the cache; macOS
  # reads it around the cache).
  for cap in 8 4 2; do
    for m in off on; do
      cold; $CAP --limit-gb $cap --out "$OUT/mark3-$m-cap$cap-cold.stats" -- \
        "$AFTER/examples/play_bench" --strategy "$SIX" --tables "$K200" --map $m --hands 4000 --seed 1 \
        --evict on > "$OUT/mark3-$m-cap$cap-cold.json" || true
      $CAP --limit-gb $cap --out "$OUT/mark3-$m-cap$cap-warm.stats" -- \
        "$AFTER/examples/play_bench" --strategy "$SIX" --tables "$K200" --map $m --hands 4000 --seed 1 \
        > "$OUT/mark3-$m-cap$cap-warm.json" || true
    done
  done
  ;;
python)
  # The Python bindings: blueprint:<file> and blueprint:<file>?map=1, every answer.
  python3 "$HERE/strategy_check.py" --strategy "$HU" --tables "$K200" --hands 500 --seed 1 \
    > "$OUT/python-hu.json"
  python3 "$HERE/strategy_check.py" --strategy "$SIX" --tables "$K200" --hands 300 --seed 1 \
    --players 6 --stack-bb 100 > "$OUT/python-six.json"
  ;;
*) echo "unknown step $step" >&2; exit 2 ;;
esac; done
