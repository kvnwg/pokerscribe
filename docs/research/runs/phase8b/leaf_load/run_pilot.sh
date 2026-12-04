#!/bin/bash
# The lab no-worse checks' pilot for one variant (PLAN.md on claude/leaf-load-checks, #184):
#   run_pilot.sh C|B
# P at 120 hands a table (seeds BASE + i, i the table's place in TUNING_TABLES), and LBR6 100
# deals with --threads 1 against V and against S (seed LSEED). At most four processes at once,
# nice 10. Each piece writes its file at its end (NAME.part, then renamed); a piece killed
# before then is rerun from the start on its own seed. Never pooled with judged runs.
set -uo pipefail
V=${1:?C or B}
H=$(dirname "$(realpath "$0")")
SP=$(dirname "$H")
L=$SP/s1b_lab                           # lab_r0.bps, its leaf tables (as S1b's lab runs)
REPO=$SP/wt30                           # fd287da, #183's head
SRCH=$H/bin/search.fd287da              # built from it
PYB=$SP/py183                           # its bindings, on PYTHONPATH only
T=/root/abstraction/k10
case $V in
  C) BASE=1301601; LSEED=1301631; OPT="&leaf-values=f16" ;;
  B) BASE=1301651; LSEED=1301681; OPT="&leaf-choice=opponent" ;;
  *) echo "C or B" >&2; exit 2 ;;
esac
OUT=$H/pilot_$V
mkdir -p "$OUT"
S="search6:lab_r0.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_r0.bps.leaf&map=1"
VN="$S$OPT"
cd "$L"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }
log "start $V: commit $(git -C "$REPO" rev-parse --short HEAD)$(git -C "$REPO" status --porcelain | grep -q . && echo ' (dirty)'), search $(sha256sum "$SRCH" | cut -c1-16), bindings $(sha256sum "$PYB"/pokerscribe_engine/*.so | cut -c1-16), lab_r0.bps $(sha256sum lab_r0.bps | cut -c1-16), leaf $(sha256sum lab_r0.bps.leaf | cut -c1-16)"

piece() { # NAME: runs it unless NAME's file exists
  local n=$1 f
  case $n in P-*) f=$OUT/$n.json ;; L-*) f=$OUT/$n.csv ;; esac
  [ -f "$f" ] && return 0
  rm -f "$OUT/$n".*
  log "$n: start"
  local t0=$SECONDS code
  case $n in
    P-*)
      local tb=${n#P-} i seed
      i=$(cd "$REPO" && python3 -c "import sys; sys.path.insert(0, 'tools'); import simulate; print(simulate.TUNING_TABLES.index('$tb'))")
      seed=$((BASE + i))
      ( time PYTHONPATH=$PYB nice -n 10 python3 "$REPO/tools/compare.py" "$VN" 120 --base "$S" --tables "$tb" \
          --seed "$seed" --jobs 1 --save "$OUT/$n.part" > "$OUT/$n.out" 2> "$OUT/$n.err" ) 2> "$OUT/$n.time"
      code=$?
      [ $code -eq 0 ] && mv "$OUT/$n.part" "$f" ;;
    L-*)
      local who=${n#L-} against
      [ "$who" = V ] && against=$VN || against=$S
      ( time nice -n 10 "$SRCH" lbr6 --against "$against" --settings wide-t --players 6 --deals 100 --seed "$LSEED" \
          --threads 1 --tables "$T" --out "$OUT/$n.json" --deal-rows "$OUT/$n.part" > "$OUT/$n.out" 2> "$OUT/$n.err" ) \
          2> "$OUT/$n.time"
      code=$?
      [ $code -eq 0 ] && mv "$OUT/$n.part" "$f" ;;
  esac
  log "$n: exit $code, $((SECONDS - t0)) s"
  return $code
}
export -f piece log
export OUT REPO SRCH PYB T BASE LSEED S VN L

TABLES=$(cd "$REPO" && python3 -c "import sys; sys.path.insert(0, 'tools'); import simulate; print(' '.join(simulate.TUNING_TABLES))")
{ echo L-V; echo L-S; for tb in $TABLES; do echo "P-$tb"; done; } | xargs -P 4 -I{} bash -c 'piece {}'
log "all ended: $(ls "$OUT"/P-*.json "$OUT"/L-*.csv 2>/dev/null | wc -l) of 9 files"
