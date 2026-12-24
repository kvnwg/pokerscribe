#!/bin/bash
# E1 and E2, the lab bank: experiments.md, "S0: E1 and E2, the lab bank, pre-registered (3 Dec
# 2026)" and its amendment. R first (the arena's and tables' reference), then B1 to B5; each
# run's readings follow its training; E2's readings of the 16M and 32M files come last.
# Every step is skipped when its result is already there, so the script can be stopped (the
# trainer saves on SIGTERM) and started again. Big files stay in the scratch directory; results
# (small) are written here, in results/.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/77f79a2d-dda4-5e8e-8a51-ad8c27e8edb3/scratchpad
B=$SP/bank/bin/blueprint
L=$SP/bank/bin/lbr6
PY=$SP/venv/bin/python
REPO=/home/user/pokerscribe
RUNS=$SP/bank/runs
W=$(dirname "$(realpath "$0")")
# Results go to $BANK_OUT while the bank runs (outside the repository, so the pull request is not
# pushed at every step) and are copied into results/ at milestones.
OUT=${BANK_OUT:-$W/results}
mkdir -p "$OUT" "$RUNS" "$SP/bank/files"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

train() { # name
  local n=$1
  for until in 16000000 32000000 64000000; do
    [ -f "$RUNS/$n/strategy-$until.bps" ] && continue
    log "train-$n-$until"
    "$B" train --spec "$W/specs/$n.json" --dir "$RUNS/$n" --until "$until" >> "$OUT/train-$n.jsonl"
  done
}
lbr() { # name, file, seed, settings, deals
  [ -f "$OUT/lbr6-$1.json" ] && return
  log "lbr6-$1"
  "$L" --against "blueprint:$2" --settings "$4" --deals "$5" --seed "$3" --threads 4 \
     --out "$OUT/lbr6-$1.json.tmp" --deal-rows "$OUT/lbr6-$1.csv" > "$OUT/lbr6-$1.out" 2>&1
  mv "$OUT/lbr6-$1.json.tmp" "$OUT/lbr6-$1.json"
}
arena() { # name, candidate (at one seat among five R)
  [ -f "$OUT/arena-$1.json" ] && return
  log "arena-$1"
  "$B" table-match --strategies "$RUNS/R/strategy-64000000.bps,$2" --deals 400000 --seed 1301903 \
     --threads 4 --shared-randomness on --out "$OUT/arena-$1.json.tmp" > "$OUT/arena-$1.out" 2>&1
  mv "$OUT/arena-$1.json.tmp" "$OUT/arena-$1.json"
}
TABLES=(mixed stations nits tags lags maniacs fish247)
tables() { # name, candidate (against R)
  local k t
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/tables-$1-$t.json" ] && continue
    log "tables-$1-$t"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "blueprint:$2" 6000 --base "blueprint:$RUNS/R/strategy-64000000.bps" \
       --tables "$t" --seed $((1301910 + k)) --jobs 4 --save "$OUT/tables-$1-$t.json.tmp" \
       > "$OUT/tables-$1-$t.out" 2>&1)
    mv "$OUT/tables-$1-$t.json.tmp" "$OUT/tables-$1-$t.json"
  done
}
br6() { # name, file
  [ -f "$OUT/br6-$1.json" ] && return
  log "br6-$1"
  "$B" respond --strategy "$2" --out "$SP/bank/files/br6-$1.bps" --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > "$OUT/br6-$1.json.tmp" 2> "$OUT/br6-$1.err"
  mv "$OUT/br6-$1.json.tmp" "$OUT/br6-$1.json"
  rm -f "$SP/bank/files/br6-$1.bps"
}

for n in R B1 B2 B3 B4 B5; do
  train "$n"
  F=$RUNS/$n/strategy-64000000.bps
  lbr "widet-$n-1301909" "$F" 1301909 wide-t 3000
  lbr "widet-$n-1300911" "$F" 1300911 wide-t 3000
  lbr "fcpa6-$n-1301905" "$F" 1301905 fcpa6 20000
  lbr "fcpa6-$n-1301906" "$F" 1301906 fcpa6 20000
  if [ "$n" != R ]; then
    arena "$n" "$F"
    tables "$n" "$F"
  fi
  br6 "$n" "$F"
done
log "e1-done"

# E2: the 16M and 32M files on LBR6-wide-T (1,301,909) and LBR6 fcpa6 (1,301,905). BR6 on the
# 16M files is decided after E1 (only if E1's BR6 training sd is above 1).
for n in R B1 B2 B3 B4 B5; do
  for it in 16000000 32000000; do
    F=$RUNS/$n/strategy-$it.bps
    lbr "widet-$n-$((it / 1000000))M-1301909" "$F" 1301909 wide-t 3000
    lbr "fcpa6-$n-$((it / 1000000))M-1301905" "$F" 1301905 fcpa6 20000
  done
done
log "e2-done"
