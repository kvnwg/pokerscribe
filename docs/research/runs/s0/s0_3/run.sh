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
#
# WORK holds what is too large to commit (tables 2 GB, the lab file 0.9 GB, candidates 1.2 GB).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../../.." && pwd)
WORK=${WORK:-/home/user/s03}
TABLES=${TABLES:-/home/user/k200}
LAB=${LAB:-/home/user/s03lab}
THREADS=${THREADS:-4}
BANK="$ROOT/engine/target/release/bank"

build() {
  (cd "$ROOT/engine" && cargo build --release -p bank --bin bank -p abstraction \
    --bin abstraction-build -p blueprint --example six_max_lab)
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
    # The turn strata in two shards of 2 threads, the river strata in two shards of 1 thread,
    # then the merge runs (they measure only what takes a failed spot's place). Started again,
    # each run skips the spots already in its output. PREREG.md, section 9.
    n=${2:?stage number}
    turns=$(cat "$HERE/stage$n.turns.per")
    rivers=$(cat "$HERE/stage$n.rivers.per")
    cands=$(ls "$WORK"/harvest/L?.jsonl | paste -sd, -)
    run() {
      # Amendment 1 (PREREG.md, section 13): turn references at most 2,000 iterations,
      # three-way rivers at most 32M.
      "$BANK" errors --candidates "$cands" --tables "$TABLES" --seed 1316407 \
        --turn-max-iterations 2000 --multi-stages 4000000,8000000,16000000,32000000 "$@"
    }
    mkdir -p "$WORK/stage$n"
    cd "$WORK/stage$n"
    for k in 0 1; do
      run --per "$turns" --threads 2 --shard $k/2 --out turns$k.jsonl \
        --solved turns$k.solved.jsonl >> turns$k.log 2>&1 &
      run --per "$rivers" --threads 1 --shard $k/2 --out rivers$k.jsonl \
        --solved rivers$k.solved.jsonl >> rivers$k.log 2>&1 &
    done
    wait
    for kind in turns rivers; do
      python3 "$HERE/dedup.py" $kind.jsonl ${kind}0.jsonl ${kind}1.jsonl
      python3 "$HERE/dedup.py" $kind.solved.jsonl ${kind}0.solved.jsonl ${kind}1.solved.jsonl
    done
    run --per "$rivers" --threads 4 --out rivers.jsonl --solved rivers.solved.jsonl >> merge.log 2>&1
    run --per "$turns" --threads 4 --out turns.jsonl --solved turns.solved.jsonl >> merge.log 2>&1
    cat turns.jsonl rivers.jsonl > "$HERE/results-stage$n.jsonl"
    cat turns*.log rivers*.log merge.log > "$HERE/stage$n.log"
    ;;
  summary)
    n=${2:?stage number}
    "$BANK" errors --summary "$HERE/results-stage$n.jsonl" \
      --strata "$(ls "$HERE"/harvest/L?.strata.json | paste -sd, -)" \
      --json "$HERE/summary-stage$n.json" | tee "$HERE/summary-stage$n.txt"
    ;;
  *)
    sed -n '2,12p' "$0"
    exit 1
    ;;
esac
