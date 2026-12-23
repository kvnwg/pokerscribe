#!/bin/bash
# AUDIT scratch, $0, never merged. One container's arm: V (trained partly against tables of random
# weak bots, abstract_game/src/population.rs) and E (plain self-play), same tree, buckets and seed,
# about equal CPU, read at two rungs. Every step is skipped when its result is there, so run it again
# after a restart.   bash scratch/pop/run.sh ARM RHO SEAT SEED      from the repository's root
set -uo pipefail
ARM=$1; RHO=$2; SEAT=$3; SEED=$4
REPO=$(pwd); P=$REPO/scratch/pop; W=${W:-/root/pop}; OUT=${OUT:-$P/results/$ARM}; export OUT
T=${THREADS:-4}; V_ITERS=${V_ITERS:-"8000000 32000000"}; E_ITERS=${E_ITERS:-"22000000 88000000"}
B0_HANDS=${B0_HANDS:-"3000 9000"}; VE_HANDS=${VE_HANDS:-"6000 30000"}; DEALS=${DEALS:-"3000 12000"}; ARENA=${ARENA:-"200000 1000000"}
BIN=${BIN:-$REPO/engine/target/release}; mkdir -p "$W" "$OUT"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
if [ ! -x "$BIN/blueprint" ]; then log build
  (cd engine && cargo build --release -p blueprint -p lbr6 -p abstraction --bins && PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release -p py --features python) > "$W/build.log" 2>&1 || { log "BUILD FAILED"; exit 2; }
fi
[ -f "$W/pokerscribe_engine.abi3.so" ] || cp "$BIN/libpokerscribe_engine.so" "$W/pokerscribe_engine.abi3.so"
python3 -c "import treys" 2>/dev/null || pip install -q treys
if [ ! -f "$W/k10/flop.abs" ]; then log k10; "$BIN/abstraction-build" build --out "$W/k10" --buckets 10 > "$W/k10.log" 2>&1; fi
sha256sum "$W"/k10/*.abs | cut -c1-16 | tr '\n' ' ' | grep -q "222620ba24c6e719 db7e624305f6e3dd 3e4caf6920def81a" || { log "K10 DIFFERS"; exit 2; }
cat > "$W/spec.json" <<J
{"players":6,"stack_bb":100,"menu":"six-lean","limp":"merged","abstraction":"$W/k10","training":{"seed":$SEED,"threads":$T,"compact_scale":100.0,"regret_floor":-3100000.0,"linear":[437500,17500000],"dense":{}}}
J
train() { # name iterations rho
  [ -f "$W/$1/strategy-$2.bps" ] && [ -f "$W/$1/done-$2" ] && return
  log "train $1 $2"
  POP_RHO=$3 POP_SEAT=$SEAT "$BIN/blueprint" train --spec "$W/spec.json" --dir "$W/$1" --until "$2" --every-minutes 20 >> "$OUT/train-$1.jsonl" 2>> "$W/train-$1.err" || { log "TRAIN FAILED $1 $2"; exit 2; }
  touch "$W/$1/done-$2"
}
a() { echo "blueprint:$W/$1/strategy-$2.bps?tables=$W/k10&read=never-all-in+near-all-in&map=1"; }
tables=mixed,stations,nits,tags,lags,maniacs,fish247,recs,recmix
cmp() { # name other base hands
  PYTHONPATH=$W python3 "$P/cmp.py" --each "$OUT/$1" "$tables" "$2" "$4" --base "$3" --jobs "$T" 2>> "$W/cmp.err" || log "CMP FAILED $1"
}
lbr() { # name file settings deals
  [ -f "$OUT/$1.json" ] && return
  "$BIN/lbr6" --against "blueprint:$2?read=never-all-in+near-all-in" --tables "$W/k10" --settings "$3" --deals "$4" --seed 7700200 --threads "$T" --load map --out "$W/tmp.json" --deal-rows "$W/$1.csv" > "$OUT/$1.txt" 2>&1 && mv "$W/tmp.json" "$OUT/$1.json" || log "LBR6 FAILED $1"
}
match() { # name base arm deals
  [ -f "$OUT/$1.json" ] && return
  "$BIN/blueprint" table-match --strategies "$2?read=never-all-in+near-all-in,$3?read=never-all-in+near-all-in" --tables "$W/k10" --deals "$4" --seed 7700300 --threads "$T" --aivat off --map on > "$W/tmp.json" 2>> "$W/match.err" && mv "$W/tmp.json" "$OUT/$1.json" || log "MATCH FAILED $1"
}
r=0
for v in $V_ITERS; do
  r=$((r+1)); e=$(echo $E_ITERS | cut -d' ' -f$r); bh=$(echo $B0_HANDS | cut -d' ' -f$r); vh=$(echo $VE_HANDS | cut -d' ' -f$r)
  d=$(echo $DEALS | cut -d' ' -f$r); m=$(echo $ARENA | cut -d' ' -f$r)
  [ -f "$OUT/rung$r.done" ] && continue
  train V $v "$RHO"; train E $e 0
  V=$W/V/strategy-$v.bps; E=$W/E/strategy-$e.bps
  # V against E at tables matched to real hands (the manager's extra check, x14 from its own worktree)
  X14=${X14:-/root/x14wt/audit_scratch/x14/target/release/x14}
  if [ -x "$X14" ] && [ ! -f "$OUT/pair_r$r.txt" ]; then log "pair rung $r"
    "$X14" --bp "$V" --opp "$E" --tables "$W/k10" --pair yes --hands 400000 --seed 1200 --threads "$T" > "$W/pair.tmp" 2>> "$W/pair.err" && mv "$W/pair.tmp" "$OUT/pair_r$r.txt" || log "PAIR FAILED $r"
  fi
  log "read rung $r"
  match "r$r-one-V-among-E" "$E" "$V" "$m"; match "r$r-one-E-among-V" "$V" "$E" "$m"
  cmp "r$r-V-B0" "$(a V $v)" "{}" "$bh"
  cmp "r$r-V-E" "$(a V $v)" "$(a E $e)" "$vh"
  cmp "r$r-E-B0" "$(a E $e)" "{}" "$bh"
  for x in V E; do f=$V; [ $x = E ] && f=$E; lbr "r$r-fcpa6-$x" "$f" fcpa6 "$d"; lbr "r$r-wide-$x" "$f" wide-t "$d"; done
  touch "$OUT/rung$r.done"; log "rung $r done"
  python3 "$P/show.py" "r$r-V-B0" "r$r-E-B0" "r$r-V-E" | tee "$OUT/rung$r-summary.txt"
done
log "all done"
