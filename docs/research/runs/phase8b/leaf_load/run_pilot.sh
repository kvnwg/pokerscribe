#!/bin/bash
# The lab no-worse checks' pilot for one variant (PLAN.md on claude/leaf-load-checks, #184):
#   run_pilot.sh C|B [r0|n|nn]
# r0 (the default): the purified lab R0, lab_r0.bps, as first run. n: the unpurified lab file,
# lab_n.bps, with its leaf tables and Amendment 2's seeds, into pilot_C_n or pilot_B_n. nn
# (Amendment 3): lab_n.bps read with never-all-in+near-all-in on both arms, on the build from
# main at #192's merge (4add526: search, bindings, tools), into pilot_C_nn or pilot_B_nn.
# P at 120 hands a table (seeds BASE + i, i the table's place in TUNING_TABLES), and LBR6 100
# deals with --threads 1 against V and against S (seed LSEED). At most four processes at once,
# nice 10. Each piece writes its file at its end (NAME.part, then renamed); a piece killed
# before then is rerun from the start on its own seed. Never pooled with judged runs.
set -uo pipefail
V=${1:?C or B}
H=$(dirname "$(realpath "$0")")
SP=$(dirname "$H")
L=$SP/s1b_lab                           # the lab files and their leaf tables (as S1b's lab runs)
FILE=${2:-r0}
REPO=$SP/wt30                           # fd287da, #183's head
SRCH=$H/bin/search.fd287da              # built from it
PYB=$SP/py183                           # its bindings, on PYTHONPATH only
READ=never-all-in
if [ "$FILE" = nn ]; then
  REPO=$SP/wt4add526                    # main at #192's merge
  SRCH=$L/bin/search.4add526            # built from it (--locked)
  PYB=$SP/py4add526                     # its bindings, on PYTHONPATH only
  READ=never-all-in+near-all-in
fi
T=/root/abstraction/k10
case $V$FILE in
  Cr0) BASE=1301601; LSEED=1301631 ;;
  Br0) BASE=1301651; LSEED=1301681 ;;
  Cn) BASE=1301633; LSEED=1301640 ;;   # Amendment 2
  Bn) BASE=1301683; LSEED=1301690 ;;
  Cnn) BASE=1301641; LSEED=1301648 ;; # Amendment 3
  Bnn) BASE=1301691; LSEED=1301698 ;;
  *) echo "C or B, then r0, n or nn" >&2; exit 2 ;;
esac
case $V in C) OPT="&leaf-values=f16" ;; B) OPT="&leaf-choice=opponent" ;; esac
case $FILE in
  r0) BF=lab_r0.bps; OUT=$H/pilot_$V ;;
  n) BF=lab_n.bps; OUT=$H/pilot_${V}_n ;;
  nn) BF=lab_n.bps; OUT=$H/pilot_${V}_nn ;;
esac
mkdir -p "$OUT"
S="search6:$BF?read=$READ&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=$BF.leaf&map=1"
VN="$S$OPT"
cd "$L"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }
log "start $V: commit $(git -C "$REPO" rev-parse --short HEAD)$(git -C "$REPO" status --porcelain | grep -q . && echo ' (dirty)'), search $(sha256sum "$SRCH" | cut -c1-16), bindings $(sha256sum "$PYB"/pokerscribe_engine/*.so | cut -c1-16), $BF $(sha256sum "$BF" | cut -c1-16), leaf $(sha256sum "$BF.leaf" | cut -c1-16), read=$READ"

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
