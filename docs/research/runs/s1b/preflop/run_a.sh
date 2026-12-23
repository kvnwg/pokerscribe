#!/bin/bash
# S1b step 3(a)'s judged runs at the pilot's sizes (PREREG.md, "3(a)'s sizes by the pilot's
# rule"; results/pilot_a/sizes.json from pilot_a.py): E, LBR6-wide-T against A on E's seed
# (1,302,801, the deals R was read on, so De pairs by deal), N_E deals; then T, A against R at
# each of the seven training tables on T's seeds (1,302,811 + the table's place, as Q_re's and
# Q_op's), N_T hands a table. Refuses to start if the pilot stopped. Played in shards (E 1,000
# deals, T 6,000 hands; `search lbr6 --first-deal`, `compare.py --first-hand`), which
# `tools/shards.py` puts back together as the whole run; a shard whose result is there is
# skipped, so the script can be stopped and started again.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
SEARCH=${SEARCH:-$S/bin-pf/search}
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
W=$(dirname "$(realpath "$0")")
# The checkout whose tools/compare.py plays pfsearch: names (PR #205) and the bindings built
# from it (a folder for PYTHONPATH), when they aren't this checkout's and the venv's.
REPO=${REPO:-$(cd "$W/../../../../.." && pwd)}
[ -n "${PE:-}" ] && export PYTHONPATH=$PE
OUT=$W/results/a
F=$S/files/pre/a
K10=/root/abstraction/k10
RULES=never-all-in+near-all-in
B=$S/runs/lab/strategy-64000000.bps
SIZES=$W/results/pilot_a/sizes.json
mkdir -p "$OUT" "$F"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

read -r N_E N_T STOPS < <("$PY" -c "import json; s = json.load(open('$SIZES'));
print(s['E']['N_E'], s['N_T'], len(s['stops']))")
[ "$STOPS" = 0 ] || { echo "the pilot stopped: $SIZES"; exit 1; }

for ((k = 0; k < N_E; k += 1000)); do
  n=$(( N_E - k < 1000 ? N_E - k : 1000 ))
  tag=E-A-$(printf %05d "$k")
  [ -f "$OUT/$tag.json" ] && continue
  log "$tag"
  "$SEARCH" lbr6 --against "pfsearch:$B?read=$RULES" --tables "$K10" --settings wide-t \
     --deals "$n" --first-deal "$k" --seed 1302801 --threads 4 --load map \
     --out "$OUT/$tag.json.tmp" --deal-rows "$F/$tag.csv" > "$OUT/$tag.out" 2>&1
  gzip -kf "$F/$tag.csv" && mv "$F/$tag.csv.gz" "$OUT/"
  mv "$OUT/$tag.json.tmp" "$OUT/$tag.json"
done

A="pfsearch:$B?tables=$K10&read=$RULES&map=1"
R="blueprint:$B?tables=$K10&read=$RULES&map=1"
TABLES=(mixed stations nits tags lags maniacs fish247)
for k in 0 1 2 3 4 5 6; do
  t=${TABLES[$k]}
  for ((h = 0; h < N_T; h += 6000)); do
    n=$(( N_T - h < 6000 ? N_T - h : 6000 ))
    tag=T-A-$t-$(printf %05d "$h")
    [ -f "$OUT/$tag.json" ] && continue
    log "$tag"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "$A" "$n" --first-hand "$h" --base "$R" --tables "$t" \
       --seed $((1302811 + k)) --jobs 4 --save "$F/$tag.json" > "$OUT/$tag.out" 2>&1)
    "$PY" "$W/../p_lab/reduce_tables.py" "$F/$tag.json" "$OUT/$tag.json.tmp"
    mv "$OUT/$tag.json.tmp" "$OUT/$tag.json"
  done
done
log done
