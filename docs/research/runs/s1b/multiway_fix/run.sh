#!/usr/bin/env bash
# The multiway fix's check (PREREG.md, section 4), at $0 in one container.
#
#   bash run.sh leaf     # V128's leaf tables (PREREG.md section 2), then the files' record
#   bash run.sh smoke    # the smoke run: 20 deals of each arm on 1,303,605 (not a figure)
#   bash run.sh check    # the check: every arm on 1,303,601 to 1,303,603, in PREREG's order
#
# Each run is skipped when its report is already there (so a stopped script can be started
# again); a run that stops on an error is run once more with the same command, never more.
# Every start and end goes to OUT/runs.jsonl with its wall time. No figure is printed here:
# analyze.py reads them once, after every primary run.
set -euo pipefail

MW=${MW:-/root/mw}
BIN=${BIN:-$MW/bin/search-fix}
V=${V:-$MW/runs/V128/strategy-128000000.bps}
K10=${K10:-$MW/k10}
R=never-all-in+near-all-in
MODE=${1:?leaf, smoke or check}

S="search6:$V?tables=$K10&read=$R&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=$V.leaf&map=1"
S_OFF="search6:$V?tables=$K10&read=$R&iters=400/300/1000&min=32&multi=off&leaf=$V.leaf&map=1"
declare -A AGENT=(
  [B]="$V?read=$R"
  [S]="$S"
  [S_off]="$S_OFF"
  [S_fix]="$S&mfocus=on&mkeys=bucket"
  [S_focus]="$S&mfocus=on"
)

stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }

case "$MODE" in
  leaf)
    mkdir -p "$MW/results"
    if [ ! -s "$V.leaf" ]; then
      t0=$(date +%s)
      "$BIN" leaf --strategy "$V" --tables "$K10" --deals 20000 --lanes 16 --threads 4 \
        --seed 1303604 >"$MW/results/leaf-header.json" 2>"$MW/results/leaf.err"
      echo "{\"leaf\": \"done\", \"at\": \"$(stamp)\", \"seconds\": $(( $(date +%s) - t0 ))}" \
        >>"$MW/results/leaf.jsonl"
    fi
    {
      echo "{"
      for f in "$V" "$V.leaf" "$BIN" "$K10"/*; do
        [ -f "$f" ] && echo "  \"$f\": \"$(sha256sum "$f" | cut -d' ' -f1)\","
      done
      echo "  \"at\": \"$(stamp)\""
      echo "}"
    } >"$MW/results/files.json"
    exit 0
    ;;
  smoke)
    OUT=$MW/smoke
    DEALS=20
    RUNS=()
    for a in B S_fix S S_off S_focus; do RUNS+=("$a:1303605"); done
    ;;
  check)
    OUT=$MW/check
    DEALS=1000
    RUNS=()
    for seed in 1303601 1303602 1303603; do
      for a in B S_fix S S_off; do RUNS+=("$a:$seed"); done
    done
    for seed in 1303601 1303602 1303603; do RUNS+=("S_focus:$seed"); done
    ;;
  *)
    echo "leaf, smoke or check" >&2
    exit 2
    ;;
esac
mkdir -p "$OUT"

one() {
  local arm=$1 seed=$2
  local base="$OUT/$arm-$seed"
  "$BIN" table-match --strategies "$V?read=$R,${AGENT[$arm]}" --map on \
    --deals "$DEALS" --seed "$seed" --tables "$K10" --threads 4 \
    --rows "$base.rows" --out "$base.report.json" >"$base.line.json" 2>"$base.err"
}

for run in "${RUNS[@]}"; do
  arm=${run%%:*}
  seed=${run##*:}
  base="$OUT/$arm-$seed"
  if [ -s "$base.report.json" ] && [ -s "$base.line.json" ]; then
    continue
  fi
  for attempt in 1 2; do
    t0=$(date +%s)
    echo "{\"run\": \"$arm-$seed\", \"attempt\": $attempt, \"start\": \"$(stamp)\"}" >>"$OUT/runs.jsonl"
    if one "$arm" "$seed"; then
      echo "{\"run\": \"$arm-$seed\", \"attempt\": $attempt, \"done\": \"$(stamp)\", \"seconds\": $(( $(date +%s) - t0 ))}" >>"$OUT/runs.jsonl"
      break
    fi
    echo "{\"run\": \"$arm-$seed\", \"attempt\": $attempt, \"error\": \"$(stamp)\", \"seconds\": $(( $(date +%s) - t0 ))}" >>"$OUT/runs.jsonl"
    rm -f "$base.report.json" "$base.line.json"
    if [ "$attempt" = 2 ]; then
      echo "{\"stopped\": \"$arm-$seed failed twice\", \"at\": \"$(stamp)\"}" >>"$OUT/runs.jsonl"
      exit 1
    fi
  done
done
echo "{\"finished\": \"$MODE\", \"at\": \"$(stamp)\"}" >>"$OUT/runs.jsonl"
