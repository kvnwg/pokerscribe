#!/bin/bash
# L1, the lab check: the cost of forgetting (PREREG.md). $0, one container (4 cores, 15 GB).
#
#   bash run.sh WORK [dry]
#
# WORK is a scratch directory holding bin/ (blueprint, lbr6, copied from the build of the
# commit PREREG.md names), tables/k10 (abstraction-build build --buckets 10), venv/ (Python with
# the engine's bindings, for compare.py), and everything big this script writes (specs/, runs/,
# files/). Results (small) go to results/ beside this script; with "dry" to WORK/dry/results and
# with the dry run's sizes and seed (PREREG.md, "The dry run"), never read.
#
# Order: the three arms to 64M (stages 16M, 32M, 64M), the 64M readings, the arms to 256M
# (stages 128M, 192M, 256M), the 256M readings. Every step is skipped when its result is there
# and every result is written under a temporary name and renamed when complete, so the script
# can be stopped and started again (a training stage resumes from its last checkpoint, saved
# every 20 minutes and on SIGTERM).
set -euo pipefail
WORK=$(realpath "$1"); MODE=${2:-full}
HERE=$(dirname "$(realpath "$0")")
REPO=$(realpath "$HERE/../../../../../..")
B=$WORK/bin/blueprint; L=$WORK/bin/lbr6; PY=$WORK/venv/bin/python
TABLES_DIR=$WORK/tables/k10
TABLES=(mixed stations nits tags lags maniacs fish247)

if [ "$MODE" = dry ]; then
  OUT=$WORK/dry/results; RUNS=$WORK/dry/runs; FILES=$WORK/dry/files
  READS=(1000000); STAGES_1=(1000000); STAGES_2=()
  T_HANDS=120; FCPA_DEALS=200; WIDE_DEALS=12; BR6_ITERS=2000000; BR6_HANDS=20000
  ARENA_DEALS=2000; OFF_HANDS=60
  S_TRAIN_E2=1308025; S_TRAIN_S=1308025
  S_T_MAIN=1308025; S_T_FRESH=1308025; S_FCPA=(1308025 1308025); S_WIDE=(1308025 1308025)
  S_BR6=1308025; S_BR6V=1308025; S_ARENA=1308025; S_OFF=1308025
else
  [ "$MODE" = full ] || { echo "mode: full or dry" >&2; exit 2; }
  OUT=$HERE/results; RUNS=$WORK/runs; FILES=$WORK/files
  READS=(64000000 256000000); STAGES_1=(16000000 32000000 64000000)
  STAGES_2=(128000000 192000000 256000000)
  T_HANDS=150000; FCPA_DEALS=100000; WIDE_DEALS=6000; BR6_ITERS=256000000; BR6_HANDS=1000000
  ARENA_DEALS=400000; OFF_HANDS=1200
  S_TRAIN_E2=1308001; S_TRAIN_S=1308002
  S_T_MAIN=1308003; S_T_FRESH=1308010; S_FCPA=(1308017 1308018); S_WIDE=(1308019 1308020)
  S_BR6=1308021; S_BR6V=1308022; S_ARENA=1308023; S_OFF=1308024
fi
mkdir -p "$OUT" "$RUNS" "$FILES" "$WORK/specs"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

# --- the specs and the record of what runs -------------------------------------------------
if [ ! -f "$OUT/specs.json" ]; then
  python3 "$HERE/specs.py" "$TABLES_DIR" "$WORK/specs" > "$OUT/specs.json.tmp"
  if [ "$MODE" = dry ]; then  # the dry run's own training seeds, so nothing of it is reused
    python3 - "$WORK/specs" "$S_TRAIN_E2" <<'EOF'
import json, sys
for arm in ("E2", "S"):
    p = f"{sys.argv[1]}/{arm}.json"; s = json.load(open(p))
    s["training"]["seed"] = int(sys.argv[2]); json.dump(s, open(p, "w"), indent=1)
EOF
  fi
  mv "$OUT/specs.json.tmp" "$OUT/specs.json"
  cp "$WORK/specs/"{E1,E2,S}.json "$OUT/"
  (cd "$WORK" && sha256sum bin/blueprint bin/lbr6 tables/k10/*.abs) > "$OUT/binaries_sha256.txt"
  (cd "$REPO" && git rev-parse HEAD) > "$OUT/commit.txt"
fi

# --- training --------------------------------------------------------------------------------
train() { # arm, until
  local dir=$RUNS/$1 f=$RUNS/$1/strategy-$2.bps
  [ -f "$f" ] && grep -q "\"until\":$2,\"arm\":\"$1\"" "$OUT/train.jsonl" 2>/dev/null && return
  log "train-$1-$2"
  "$B" train --spec "$WORK/specs/$1.json" --dir "$dir" --until "$2" --every-minutes 20 \
     > "$FILES/train-$1-$2.out" 2> "$FILES/train-$1-$2.err" &
  local pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    local rss hwm
    rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
    [ -n "$rss" ] && echo "{\"arm\":\"$1\",\"until\":$2,\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> "$OUT/mem.jsonl"
    sleep 30
  done
  wait "$pid"
  # The trainer's line (stages.jsonl's last), with the file's sha256.
  python3 - "$dir/stages.jsonl" "$f" "$1" "$2" >> "$OUT/train.jsonl" <<'EOF'
import hashlib, json, sys
line = json.loads(open(sys.argv[1]).read().strip().splitlines()[-1])
assert line["session"]["to"] == int(sys.argv[4]), line["session"]
out = {"until": int(sys.argv[4]), "arm": sys.argv[3],
       "sha256": hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest()}
out.update(line)
print(json.dumps(out, separators=(",", ":")))
EOF
}

# --- the readings ------------------------------------------------------------------------------
br6() { # name, file
  [ -f "$R/br6-$1.json" ] && return
  log "$TAG/br6-$1"
  "$B" respond --strategy "$2" --out "$FILES/br6-$TAG-$1.bps" --iterations "$BR6_ITERS" --threads 4 \
     --seed "$S_BR6" --value-hands "$BR6_HANDS" --value-seed "$S_BR6V" > "$R/br6-$1.json.tmp" 2> "$R/br6-$1.err"
  mv "$R/br6-$1.json.tmp" "$R/br6-$1.json"
  rm -f "$FILES/br6-$TAG-$1.bps"
}
lbr() { # name, file, settings, deals, seed
  [ -f "$R/lbr6-$1.json" ] && return
  log "$TAG/lbr6-$1"
  "$L" --against "blueprint:$2" --settings "$3" --deals "$4" --seed "$5" --threads 4 --load map \
     --out "$R/lbr6-$1.json.tmp" --deal-rows "$FILES/lbr6-$TAG-$1.csv" > "$R/lbr6-$1.out" 2>&1
  gzip -nc "$FILES/lbr6-$TAG-$1.csv" > "$R/lbr6-$1.csv.gz"
  mv "$R/lbr6-$1.json.tmp" "$R/lbr6-$1.json"
}
tables() { # name, candidate file, base file, first seed
  local k t
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$R/tables-$1-$t.json" ] && continue
    log "$TAG/tables-$1-$t"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "blueprint:$2?map=1" "$T_HANDS" --base "blueprint:$3?map=1" \
       --tables "$t" --seed $(($4 + k)) --jobs 4 --save "$FILES/tables-$TAG-$1-$t.json" \
       > "$R/tables-$1-$t.out" 2>&1)
    "$PY" "$HERE/reduce_tables.py" "$FILES/tables-$TAG-$1-$t.json" "$R/tables-$1-$t.json.tmp"
    mv "$R/tables-$1-$t.json.tmp" "$R/tables-$1-$t.json"
  done
}
arena() { # name, base file, arm file
  [ -f "$R/arena-$1.json" ] && return
  log "$TAG/arena-$1"
  "$B" table-match --strategies "$2,$3" --deals "$ARENA_DEALS" --seed "$S_ARENA" --threads 4 --map on \
     --out "$R/arena-$1.json.tmp" > "$R/arena-$1.out" 2>&1
  mv "$R/arena-$1.json.tmp" "$R/arena-$1.json"
}
offtree() { # candidate file, base file
  [ -f "$R/offtree.json" ] && return
  log "$TAG/offtree"
  rm -rf "$FILES/offtree-$TAG"
  (cd "$REPO" && "$PY" "$HERE/offtree.py" "blueprint:$2?map=1" "blueprint:$1?map=1" "$S_OFF" "$OFF_HANDS" 4 \
     "$FILES/offtree-$TAG" > "$R/offtree.json.tmp" 2> "$R/offtree.err")
  mv "$R/offtree.json.tmp" "$R/offtree.json"
}

readings() { # until
  TAG=$(( $1 / 1000000 ))M; R=$OUT/$TAG; mkdir -p "$R"
  local e1=$RUNS/E1/strategy-$1.bps e2=$RUNS/E2/strategy-$1.bps s=$RUNS/S/strategy-$1.bps
  # The judged readings first, then the reported ones.
  tables S-E1 "$s" "$e1" "$S_T_MAIN"
  tables S-E2 "$s" "$e2" "$S_T_MAIN"
  for a in E1:$e1 E2:$e2 S:$s; do
    lbr "fcpa6-${a%%:*}-main" "${a#*:}" fcpa6 "$FCPA_DEALS" "${S_FCPA[0]}"
    lbr "wide-t-${a%%:*}-main" "${a#*:}" wide-t "$WIDE_DEALS" "${S_WIDE[0]}"
  done
  tables S-E1-fresh "$s" "$e1" "$S_T_FRESH"
  tables S-E2-fresh "$s" "$e2" "$S_T_FRESH"
  for a in E1:$e1 E2:$e2 S:$s; do
    lbr "fcpa6-${a%%:*}-fresh" "${a#*:}" fcpa6 "$FCPA_DEALS" "${S_FCPA[1]}"
    lbr "wide-t-${a%%:*}-fresh" "${a#*:}" wide-t "$WIDE_DEALS" "${S_WIDE[1]}"
  done
  for a in E1:$e1 E2:$e2 S:$s; do br6 "${a%%:*}" "${a#*:}"; done
  arena S "$e1" "$s"
  arena E2 "$e1" "$e2"
  offtree "$s" "$e1"
  log "$TAG/done"
}

for u in "${STAGES_1[@]}"; do for arm in E1 S E2; do train "$arm" "$u"; done; done
readings "${READS[0]}"
if [ "${#STAGES_2[@]}" -gt 0 ]; then
  for u in "${STAGES_2[@]}"; do for arm in E1 S E2; do train "$arm" "$u"; done; done
  readings "${READS[1]}"
fi
log all-done
