#!/bin/bash
# HU10's development steps (PREREG section 18, step 5; the steps Addendum 1 took for HU20), in one
# detached chain, safe to rerun after a restart: finished steps are skipped, stopped runs resume.
#   1. the HU10 tabular blueprint (HU20's settings at 10 big blinds);
#   2. hu10-ff-sigma: speed and sigma M at alpha_end 0.05, A = 2^25, seed 1,305,910;
#   3. together: hu10-ff-valve at the rule's alpha_end, stopped once checkpoint 4 (A / 4) is
#      scored, seed 1,305,911; and LBR's timing on hu10-ff-sigma's mixture, deal seed 1,305,912;
#   4. plan.json gets its hu10 entry. Then Addendum 4 is written by hand, before the pilot.
# Usage: setsid nohup tools/n1/hu10_dev.sh LOGDIR < /dev/null &   (LOGDIR/hu10_dev.log, hu10_dev.done)
set -u
cd "$(dirname "$0")/../.."
L=${1:?log directory}
mkdir -p "$L"
say() { echo "$(date -u +%FT%TZ) $*" >> "$L/hu10_dev.log"; }
fail() { say "FAILED: $*"; exit 1; }
D=docs/research/runs/n1/results/development
B=/root/n1/bp/hu10
BPS=$B/strategy-64000000.bps
rm -f "$L/hu10_dev.done"
say "start"
if [ ! -f $BPS ]; then
  ( cd engine && ./target/release/blueprint train --spec ../docs/research/runs/n1/reference/hu10_small_k200.json \
      --dir $B --until 64000000 --every-minutes 10 ) > "$L/hu10_blueprint.out" 2>&1 || fail "blueprint"
fi
say "blueprint $(sha256sum $BPS | cut -c1-64)"
train() {  # name seed alpha length cap
  mkdir -p $D/$1
  python3 -W ignore -m tools.n1.train --game hu10 --form ff --arm D0 --seed $2 --alpha-end $3 --length $4 \
    --cap-hours $5 --blueprint $BPS --out $D/$1 >> $D/$1/log.txt 2>&1
}
[ -f $D/hu10-ff-sigma/done.json ] || train hu10-ff-sigma 1305910 0.05 33554432 2 || fail "hu10-ff-sigma"
say "hu10-ff-sigma done"
read -r ALPHA LEN < <(python3 -c "
from tools.n1.plan import build
h = build()['hu10']; print(h['alpha_end_rule'], h['valve_length'])") || fail "plan"
say "alpha_end $ALPHA, valve length $LEN"
T=$D/lbr-timing/hu10-ff.jsonl
if [ "$(cat $T 2>/dev/null | wc -l)" -lt 3 ]; then
  rm -f $T
  ./engine/target/release/policynet lbr --strategy $D/hu10-ff-sigma/mixture-16.json --game hu10 \
    --settings fcpa14,fcpa14,b56_14 --hands 600 --seed 1305912 --threads 2 --label hu10-ff-dev --out $T \
    > "$L/hu10_timing.out" 2>&1 &
  TP=$!
fi
scored() { grep -h '"checkpoint"' $D/hu10-ff-valve/metrics.jsonl 2>/dev/null | grep -q '"k": 4[,}]'; }
if ! scored; then
  train hu10-ff-valve 1305911 $ALPHA $LEN 7.5 &
  until scored; do
    sleep 20
    pgrep -f "out $D/hu10-ff-valve" > /dev/null || { scored || fail "hu10-ff-valve ended before A / 4"; }
  done
  pkill -TERM -f "out $D/hu10-ff-valve"
fi
say "valve run past A / 4"
[ -n "${TP:-}" ] && { wait $TP || fail "lbr timing"; }
wait
python3 -m tools.n1.plan --write > "$L/hu10_plan.out" 2>&1 || fail "plan --write"
say "plan written"; touch "$L/hu10_dev.done"
