#!/bin/bash
# S0.3: the spot bank grown and the three abstraction errors (PREREG.md). Every step at $0, in
# one container. Run from the repository root:
#
#   docs/research/runs/s0/s0_3/run.sh tables    # the k200 tables (Route L's, byte for byte)
#   docs/research/runs/s0/s0_3/run.sh train     # the lab stand-in (Route L's game, lab buckets)
#   docs/research/runs/s0/s0_3/run.sh harvest   # the five training-set lineups (the frame)
#   docs/research/runs/s0/s0_3/run.sh pilot     # the timing pilot (its own seeds; seconds only)
#   docs/research/runs/s0/s0_3/run.sh stage N   # stage N's sample (stageN.turns.per, .rivers.per)
#   docs/research/runs/s0/s0_3/run.sh summary N # stage N's summary
#   docs/research/runs/s0/s0_3/run.sh unpark    # stage 2's candidates and finished spots, to go on
#
# WORK holds what is too large to commit (tables 2 GB, the lab file 0.9 GB, candidates 1.2 GB).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../../.." && pwd)
WORK=${WORK:-/home/user/s03}
TABLES=${TABLES:-/home/user/k200}
LAB=${LAB:-/home/user/s03lab}
THREADS=${THREADS:-4}
SHARDS=${SHARDS:-8}
BANK="$ROOT/engine/target/release/bank"

build() {
  (cd "$ROOT/engine" && cargo build --release -p bank --bin bank -p abstraction \
    --bin abstraction-build -p blueprint --example six_max_lab)
}

# errors_run STAGE KIND ARGS: `bank errors` on a kind's strata at a stage's quotas. Amendment 1
# (PREREG.md, section 13): turn references at most 2,000 iterations, three-way rivers at most 32M.
errors_run() {
  local per
  per=$(cat "$HERE/stage$1.$2.per")
  shift 2
  "$BANK" errors --candidates "$(ls "$WORK"/harvest/L?.jsonl | paste -sd, -)" --per "$per" \
    --tables "$TABLES" --seed 1316407 --turn-max-iterations 2000 \
    --multi-stages 4000000,8000000,16000000,32000000 "$@"
}

case "${1:-}" in
  tables)
    build
    "$ROOT/engine/target/release/abstraction-build" build --out "$TABLES" --buckets 200 --threads "$THREADS"
    (cd "$TABLES" && sha256sum flop.abs turn.abs river.abs)
    # Route L's (runs/s1b/blueprint2/route_l/route-l.json, "tables"):
    # 668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc  flop.abs
    # 5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e  turn.abs
    # 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325  river.abs
    ;;
  train)
    build
    "$ROOT/engine/target/release/examples/six_max_lab" train --out "$LAB" --menu spec:limp=merged \
      --stages 1000000,4000000,16000000 --threads 3 --seed 1316401
    (cd "$LAB" && sha256sum strategy-16000000.bps lab.json)
    # Training on several threads doesn't repeat bit for bit: PREREG.md, section 2, has the
    # sha256 of the file the harvests played.
    ;;
  harvest)
    mkdir -p "$WORK/harvest"
    i=0
    for bots in tag,mixed,tag,mixed,random mixed,mixed,mixed,mixed,mixed tag,mixed,raise,tag,mixed \
                tag,mixed,minraise,tag,mixed tag,tag,tag,tag,tag; do
      i=$((i+1))
      "$BANK" harvest --agent "$LAB/strategy-16000000.bps" --hands 200000 --seed $((1316401+i)) \
        --bots $bots --uniform 10 --strata "$WORK/harvest/L$i.strata.json" \
        --out "$WORK/harvest/L$i.jsonl" 2>&1 | tee "$WORK/harvest/L$i.log"
    done
    cp "$WORK"/harvest/L*.strata.json "$WORK"/harvest/L*.log "$HERE/harvest/"
    ;;
  pilot)
    # Set aside with its old seeds (PREREG.md, section 14); if run again, on 1,316,408 and
    # 1,316,409 (held).
    mkdir -p "$WORK/pilot"
    cd "$WORK/pilot"
    "$BANK" harvest --agent "$LAB/strategy-16000000.bps" --hands 40000 --seed 1316408 \
      --bots tag,mixed,tag,mixed,random --uniform 10 --strata P.strata.json --out P.jsonl
    T=t2-limped-on=2,t2-limped-off=2,t2-raised-on=2,t2-raised-off=2,t2-3bet-on=2,t2-3bet-off=2
    R=r2-limped-on=2,r3-limped-on=1,r2-limped-off=2,r3-limped-off=1,r2-raised-on=2,r3-raised-on=1
    R=$R,r2-raised-off=2,r3-raised-off=1,r2-3bet-on=2,r3-3bet-on=1,r2-3bet-off=2,r3-3bet-off=1
    "$BANK" errors --candidates P.jsonl --per $T --tables "$TABLES" --seed 1316409 --threads 2 \
      --out turns.jsonl > turns.log 2>&1 &
    "$BANK" errors --candidates P.jsonl --per $R --tables "$TABLES" --seed 1316409 --threads 2 \
      --out rivers.jsonl > rivers.log 2>&1
    wait
    # Seconds only: never a loss.
    python3 "$HERE/times.py" turns.jsonl,rivers.jsonl > "$HERE/pilot/times.txt"
    ;;
  stage)
    # The turn strata two processes of 2 threads at a time, the river strata two of 1 thread,
    # each kind split in SHARDS shares taken in turn (stage 1 ran with 2, stage 2 with 8, so the
    # last hours don't wait for one half); then the merge runs (they measure only what takes a
    # failed spot's place). Started again, each run skips the spots already in its output; a
    # stage starts from the spots of the one before. Every solve gives the same answer on any
    # number of threads and shares. PREREG.md, sections 9 and 15.
    n=${2:?stage number}
    mkdir -p "$WORK/stage$n"
    cd "$WORK/stage$n"
    before="$WORK/stage$((n - 1))"
    for kind in turns rivers; do
      for k in $(seq 0 $((SHARDS - 1))); do
        for ext in jsonl solved.jsonl; do
          if [ ! -e $kind$k.$ext ] && [ -e "$before/$kind.$ext" ]; then
            cp "$before/$kind.$ext" $kind$k.$ext
          fi
        done
      done
      seq 0 $((SHARDS - 1)) | xargs -P 2 -I{} "$HERE/run.sh" share "$n" $kind {} &
    done
    wait
    for kind in turns rivers; do
      python3 "$HERE/dedup.py" $kind.jsonl $(seq -f "$kind%g.jsonl" 0 $((SHARDS - 1)))
      python3 "$HERE/dedup.py" $kind.solved.jsonl $(seq -f "$kind%g.solved.jsonl" 0 $((SHARDS - 1)))
      errors_run "$n" $kind --threads 4 --out $kind.jsonl --solved $kind.solved.jsonl >> merge.log 2>&1
    done
    cat turns.jsonl rivers.jsonl > "$HERE/results-stage$n.jsonl"
    cat turns*.log rivers*.log merge.log > "$HERE/stage$n.log"
    ;;
  unpark)
    # Puts back what a later session needs to go on with stage 2 (../SPOT_BANK_PARKED.md): the
    # candidates of its spots (and two more a stratum) as the harvest's only file, and every spot
    # measured so far as stage 1's outputs, which `stage 2` starts from and skips.
    mkdir -p "$WORK/harvest" "$WORK/stage1"
    if ls "$WORK"/harvest/L?.jsonl > /dev/null 2>&1; then
      echo "$WORK/harvest already holds candidates: set WORK to an empty directory" >&2
      exit 1
    fi
    xz -dc "$HERE/parked/candidates.jsonl.xz" > "$WORK/harvest/L1.jsonl"
    for kind in turns rivers; do
      street=${kind%s}
      cat "$HERE/results-stage1.jsonl" "$HERE/parked/results-stage2-part.jsonl" \
        | python3 -c 'import json, sys
sys.stdout.writelines(l for l in sys.stdin if json.loads(l)["attributes"]["street"] == sys.argv[1])' \
        $street > "$WORK/stage1/$kind.jsonl"
      xz -dc "$HERE/parked/solved.jsonl.xz" | python3 -c 'import json, sys
ids = {json.loads(l)["id"] for l in open(sys.argv[1])}
sys.stdout.writelines(l for l in sys.stdin if json.loads(l)["id"] in ids)' \
        "$WORK/stage1/$kind.jsonl" > "$WORK/stage1/$kind.solved.jsonl"
    done
    wc -l "$WORK"/harvest/L1.jsonl "$WORK"/stage1/*.jsonl
    ;;
  share)
    # One share of a stage (called by `stage`): share STAGE KIND K.
    n=$2 kind=$3 k=$4
    cd "$WORK/stage$n"
    threads=1
    [ "$kind" = turns ] && threads=2
    errors_run "$n" "$kind" --threads $threads --shard "$k/$SHARDS" --out "$kind$k.jsonl" \
      --solved "$kind$k.solved.jsonl" >> "$kind$k.log" 2>&1
    ;;
  summary)
    # The stage's summary and its groups; from stage 2 on, also those of its new spots alone
    # (the ones the stage before didn't hold; PREREG.md, section 15).
    n=${2:?stage number}
    strata=$(ls "$HERE"/harvest/L?.strata.json | paste -sd, -)
    "$BANK" errors --summary "$HERE/results-stage$n.jsonl" --strata "$strata" \
      --json "$HERE/summary-stage$n.json" | tee "$HERE/summary-stage$n.txt"
    python3 "$HERE/groups.py" "$HERE/summary-stage$n.json" > "$HERE/groups-stage$n.md"
    if [ "$n" -gt 1 ]; then
      new=$(mktemp)
      python3 - "$HERE/results-stage$((n - 1)).jsonl" "$HERE/results-stage$n.jsonl" > "$new" <<'PY'
import json, sys
old = {json.loads(line)["id"] for line in open(sys.argv[1])}
sys.stdout.writelines(line for line in open(sys.argv[2]) if json.loads(line)["id"] not in old)
PY
      "$BANK" errors --summary "$new" --strata "$strata" \
        --json "$HERE/summary-stage$n-new.json" > "$HERE/summary-stage$n-new.txt"
      python3 "$HERE/groups.py" "$HERE/summary-stage$n-new.json" > "$HERE/groups-stage$n-new.md"
      rm "$new"
    fi
    ;;
  *)
    sed -n '2,13p' "$0"
    exit 1
    ;;
esac
