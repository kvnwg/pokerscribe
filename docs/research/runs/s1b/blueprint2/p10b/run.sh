#!/bin/bash
# Part 10b: the storage rule's checks on design B's shared storage (PREREG.md). $0, one
# container (4 cores, 15.7 GB).
#
#   bash run.sh WORK [dry]
#
# WORK is a scratch directory holding bin/ (blueprint, lbr6 and the p10b_scale example, copied
# from the release build of the commit that adds PREREG.md) and everything big this script
# writes (specs/, runs/, files/). The k10 tables are /root/abstraction/k10 and the k5 tables
# /root/abstraction/k5 (PREREG.md, sections 2 and 4). Results (small) go to results/ beside
# this script; with "dry" to WORK/dry/results, with the dry run's sizes and seed (PREREG.md,
# section 10), never read.
#
# Order (PREREG.md, section 11): C1, C2(b), C6, the three arms to 64M, BR6 on each, LBR6-wide-T
# on each. Every step is skipped when its result is there and every result is written under a
# temporary name and renamed when complete, so the script can be stopped and started again (a
# training resumes from its last checkpoint, saved every 20 minutes and on SIGTERM).
set -euo pipefail
WORK=$(realpath "$1"); MODE=${2:-full}
HERE=$(dirname "$(realpath "$0")")
REPO=$(realpath "$HERE/../../../../../..")
B=$WORK/bin/blueprint; L=$WORK/bin/lbr6; P=$WORK/bin/p10b_scale
K10=/root/abstraction/k10; K5=/root/abstraction/k5
MW="python3 $HERE/memwatch.py"
GUARD=14500000000  # PREREG.md 6(d): L = 14.5 GB

if [ "$MODE" = dry ]; then
  OUT=$WORK/dry/results; RUNS=$WORK/dry/runs; FILES=$WORK/dry/files; SPECS=$WORK/dry/specs
  ARM_ITERS=300000; BR6_ITERS=2000000; BR6_HANDS=20000; WIDE_DEALS=12
  R_ITERS=300000; R_STOP=100003; R_TERM_AFTER=10; B_ITERS=50000
  S_BR6=1308039; S_BR6V=1308039; S_WIDE=1308039; DRY=--dry
else
  [ "$MODE" = full ] || { echo "mode: full or dry" >&2; exit 2; }
  OUT=$HERE/results; RUNS=$WORK/runs; FILES=$WORK/files; SPECS=$WORK/specs
  ARM_ITERS=64000000; BR6_ITERS=256000000; BR6_HANDS=1000000; WIDE_DEALS=6000
  R_ITERS=4000000; R_STOP=1000003; R_TERM_AFTER=120; B_ITERS=1000000
  S_BR6=1308034; S_BR6V=1308035; S_WIDE=1308036; DRY=
fi
mkdir -p "$OUT" "$RUNS" "$FILES" "$SPECS"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

# --- the specs and the record of what runs ---------------------------------------------------
if [ ! -f "$OUT/specs.json" ]; then
  python3 "$HERE/specs.py" "$K10" "$SPECS" $DRY > "$OUT/specs.json.tmp"
  cp "$SPECS/"{X1,X2,S,R,B}.json "$OUT/"
  (cd "$WORK" && sha256sum bin/blueprint bin/lbr6 bin/p10b_scale) > "$OUT/binaries_sha256.txt"
  sha256sum "$K10"/*.abs >> "$OUT/binaries_sha256.txt"
  (cd "$REPO" && git rev-parse HEAD) > "$OUT/commit.txt"
  mv "$OUT/specs.json.tmp" "$OUT/specs.json"
fi

# --- C1: strategy equivalence (exact) ----------------------------------------------------------
c1() { # name, env (or -), crate, test file, ignored (0/1)
  local name=$1 env=$2 crate=$3 file=$4 ign=$5
  [ -f "$OUT/c1/$name.json" ] && return
  mkdir -p "$OUT/c1"; log "c1-$name"
  local args=(test --release --locked -p "$crate" --test "$file")
  [ "$ign" = 1 ] && args+=(-- --ignored)
  local start=$SECONDS code=0
  (cd "$REPO/engine" && if [ "$env" = - ]; then cargo "${args[@]}"; else env $env cargo "${args[@]}"; fi) \
     > "$OUT/c1/$name.log" 2>&1 || code=$?
  local passed failed ignored
  passed=$(grep -Eo '[0-9]+ passed' "$OUT/c1/$name.log" | awk '{s+=$1} END {print s+0}')
  failed=$(grep -Eo '[0-9]+ failed' "$OUT/c1/$name.log" | awk '{s+=$1} END {print s+0}')
  ignored=$(grep -Eo '[0-9]+ ignored' "$OUT/c1/$name.log" | awk '{s+=$1} END {print s+0}')
  echo "{\"test\":\"$name\",\"crate\":\"$crate\",\"file\":\"$file\",\"ignored_run\":$ign,\"env\":\"$env\",\"exit\":$code,\"passed\":$passed,\"failed\":$failed,\"ignored\":$ignored,\"seconds\":$((SECONDS - start))}" \
     > "$OUT/c1/$name.json"
}
if [ "$MODE" = full ]; then
  c1 p0_groups - blueprint bp2_p0_groups 0
  c1 p3_dense - blueprint bp2_p3_dense 0
  c1 p4_file - blueprint bp2_p4_file 0
  c1 p5_play - blueprint bp2_p5_play 0
  c1 p5_lbr6 - lbr6 bp2_p5_lbr6 0
  c1 p6_leaf - search bp2_p6_leaf 0
  c1 p6_job - search bp2_p6_job 0
  c1 p7_read - search bp2_p7_read 0
  c1 p9_stream - blueprint bp2_p9_stream 0
  c1 golden_blueprint - blueprint bp2_golden 0
  c1 golden_search - search bp2_golden 0
  c1 p3_dense_built "BLUEPRINT_TABLES=$K10" blueprint bp2_p3_dense 1
  c1 p9_stream_built "BLUEPRINT_TABLES=$K10" blueprint bp2_p9_stream 1
  c1 p7_read_built "BLUEPRINT_TABLES=$K10 BLUEPRINT_OTHER_TABLES=$K5" search bp2_p7_read 1
fi

# --- C2(b): a lab run stopped and resumed (exact) ---------------------------------------------
if [ ! -f "$OUT/c2.json" ]; then
  one=$RUNS/R-one; st=$RUNS/R-stopped
  if [ ! -f "$one/strategy-$R_ITERS.bps" ]; then
    log c2-one; rm -rf "$one"
    "$B" train --spec "$SPECS/R.json" --dir "$one" --until "$R_ITERS" > "$FILES/c2-one.out" 2> "$FILES/c2-one.err"
  fi
  if [ ! -f "$st/strategy-$R_ITERS.bps" ]; then
    log c2-stopped; rm -rf "$st"
    "$B" train --spec "$SPECS/R.json" --dir "$st" --until "$R_STOP" > "$FILES/c2-stopped-1.out" 2> "$FILES/c2-stopped-1.err"
    "$B" train --spec "$SPECS/R.json" --dir "$st" --until "$R_ITERS" > "$FILES/c2-stopped-2.out" 2> "$FILES/c2-stopped-2.err" &
    pid=$!; sleep "$R_TERM_AFTER"; kill -TERM "$pid" 2>/dev/null || true; wait "$pid" || true
    "$B" train --spec "$SPECS/R.json" --dir "$st" --until "$R_ITERS" > "$FILES/c2-stopped-3.out" 2> "$FILES/c2-stopped-3.err"
  fi
  mkdir -p "$OUT/c2"
  cp "$one/log.jsonl" "$OUT/c2/one-log.jsonl"; cp "$st/log.jsonl" "$OUT/c2/stopped-log.jsonl"
  cat "$FILES"/c2-*.out > "$OUT/c2/train.jsonl"
  python3 "$HERE/same_run.py" "$one" "$st" "$R_ITERS" > "$OUT/c2.json.tmp" || true
  mv "$OUT/c2.json.tmp" "$OUT/c2.json"
fi

# --- C6: representative scale (measured) -------------------------------------------------------
mkdir -p "$OUT/c6"
if [ "$MODE" = full ] && [ ! -f "$OUT/c6/a.json" ]; then
  log c6-a; code=0
  $MW "$OUT/c6/a.mem.jsonl" 2 -- env BP2_FULL_B=1 bash -c \
     "cd '$REPO/engine' && cargo test --release --locked -p abstract_game --test bp2_p2_groups -- --ignored --nocapture" \
     > "$OUT/c6/a.log" 2>&1 || code=$?
  echo "{\"exit\":$code,\"passed\":$(grep -Eo '[0-9]+ passed' "$OUT/c6/a.log" | awk '{s+=$1} END {print s+0}'),\"failed\":$(grep -Eo '[0-9]+ failed' "$OUT/c6/a.log" | awk '{s+=$1} END {print s+0}')}" > "$OUT/c6/a.json"
fi
BSPEC=$SPECS/B.json; [ "$MODE" = dry ] && BSPEC=$SPECS/S.json  # the dry run: six-lean shared
if [ ! -f "$OUT/c6/open.json" ]; then
  log c6-open; rm -rf "$RUNS/B-open"
  $MW "$OUT/c6/open.mem.jsonl" 2 --guard "$GUARD" -- "$P" --spec "$BSPEC" --dir "$RUNS/B-open" \
     > "$OUT/c6/open.json.tmp" 2> "$OUT/c6/open.err"
  mv "$OUT/c6/open.json.tmp" "$OUT/c6/open.json"
fi
if [ ! -f "$OUT/c6/decision.json" ]; then
  python3 - "$OUT/c6/open.json" "$OUT/c6/open.mem.jsonl" "$GUARD" > "$OUT/c6/decision.json.tmp" <<'EOF'
import json, sys
GB = 1e9
opened = json.loads(open(sys.argv[1]).read().strip().splitlines()[-1])
lines = [json.loads(l) for l in open(sys.argv[2])]
kernel = max(l.get("peak_resident_bytes", 0) for l in lines)
base = max(opened["peak_resident_bytes"] or 0, kernel)
arrays = 9.25 * GB  # PREREG.md 6(b): the model's dense arrays for design B at k10
limit = int(sys.argv[3])
proj = {t: base + arrays + 0.25 * GB * t + 0.5 * GB for t in (4, 3, 2, 1)}
fit = [t for t in (4, 3, 2, 1) if proj[t] <= limit]
out = {"base_bytes": base, "open_peak_bytes": opened["peak_resident_bytes"], "kernel_peak_bytes": kernel,
       "arrays_bytes": arrays, "limit_bytes": limit, "projection_bytes": proj,
       "threads": fit[0] if fit else 4, "huge_pages": bool(fit)}
print(json.dumps(out))
EOF
  mv "$OUT/c6/decision.json.tmp" "$OUT/c6/decision.json"
fi
if [ ! -f "$OUT/c6/train.json" ]; then
  T=$(python3 -c "import json; print(json.load(open('$OUT/c6/decision.json'))['threads'])")
  HP=$(python3 -c "import json; print('on' if json.load(open('$OUT/c6/decision.json'))['huge_pages'] else 'off')")
  [ "$MODE" = dry ] && { T=4; HP=on; }
  log "c6-train-t$T-hp$HP"; rm -rf "$RUNS/B"; code=0
  $MW "$OUT/c6/train.mem.jsonl" 1 --guard "$GUARD" -- "$P" --spec "$BSPEC" --dir "$RUNS/B" \
     --until "$B_ITERS" --threads "$T" --huge-pages "$HP" --every-minutes 20 \
     > "$OUT/c6/train.out" 2> "$OUT/c6/train.err" || code=$?
  info=0
  if [ -f "$RUNS/B/strategy-$B_ITERS.bps" ]; then
    $MW "$OUT/c6/info.mem.jsonl" 2 -- "$B" info "$RUNS/B/strategy-$B_ITERS.bps" > "$OUT/c6/info.json" 2> "$OUT/c6/info.err" || info=$?
  else
    info=-1
  fi
  echo "{\"exit\":$code,\"threads\":$T,\"huge_pages\":\"$HP\",\"info_exit\":$info,\"checkpoint_bytes\":$(stat -c %s "$RUNS/B/checkpoint.ckpt" 2>/dev/null || echo null)}" > "$OUT/c6/train.json"
fi

# --- C3 and C4: the arms ---------------------------------------------------------------------
train() { # arm
  local dir=$RUNS/$1 f=$RUNS/$1/strategy-$ARM_ITERS.bps
  [ -f "$f" ] && grep -q "\"arm\":\"$1\"" "$OUT/train.jsonl" 2>/dev/null && return
  log "train-$1"
  $MW "$OUT/mem-$1.jsonl" 30 -- "$B" train --spec "$SPECS/$1.json" --dir "$dir" --until "$ARM_ITERS" \
     --every-minutes 20 > "$FILES/train-$1.out" 2> "$FILES/train-$1.err"
  python3 - "$dir/stages.jsonl" "$f" "$1" "$ARM_ITERS" >> "$OUT/train.jsonl" <<'EOF'
import hashlib, json, sys
line = json.loads(open(sys.argv[1]).read().strip().splitlines()[-1])
assert line["session"]["to"] == int(sys.argv[4]), line["session"]
h = hashlib.sha256()
with open(sys.argv[2], "rb") as f:
    for b in iter(lambda: f.read(1 << 20), b""):
        h.update(b)
out = {"arm": sys.argv[3], "until": int(sys.argv[4]), "sha256": h.hexdigest()}
out.update(line)
print(json.dumps(out, separators=(",", ":")))
EOF
  cp "$dir/log.jsonl" "$OUT/log-$1.jsonl"
}
br6() { # arm
  [ -f "$OUT/br6-$1.json" ] && return
  log "br6-$1"
  "$B" respond --strategy "$RUNS/$1/strategy-$ARM_ITERS.bps" --out "$FILES/br6-$1.bps" \
     --iterations "$BR6_ITERS" --threads 4 --seed "$S_BR6" --value-hands "$BR6_HANDS" \
     --value-seed "$S_BR6V" > "$OUT/br6-$1.json.tmp" 2> "$OUT/br6-$1.err"
  mv "$OUT/br6-$1.json.tmp" "$OUT/br6-$1.json"
  rm -f "$FILES/br6-$1.bps"
}
widet() { # arm
  [ -f "$OUT/lbr6-wide-t-$1.json" ] && return
  log "lbr6-wide-t-$1"
  "$L" --against "blueprint:$RUNS/$1/strategy-$ARM_ITERS.bps" --settings wide-t --deals "$WIDE_DEALS" \
     --seed "$S_WIDE" --threads 4 --load map --out "$OUT/lbr6-wide-t-$1.json.tmp" \
     --deal-rows "$FILES/lbr6-wide-t-$1.csv" > "$OUT/lbr6-wide-t-$1.out" 2>&1
  gzip -nc "$FILES/lbr6-wide-t-$1.csv" > "$OUT/lbr6-wide-t-$1.csv.gz"
  mv "$OUT/lbr6-wide-t-$1.json.tmp" "$OUT/lbr6-wide-t-$1.json"
}
for a in X1 X2 S; do train "$a"; done
for a in X1 X2 S; do br6 "$a"; done
for a in X1 X2 S; do widet "$a"; done
log done
python3 "$HERE/summarize.py" "$OUT" > "$OUT/summary.txt.tmp" && mv "$OUT/summary.txt.tmp" "$OUT/summary.txt"
