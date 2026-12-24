#!/bin/bash
# E1b, the no-pruning lab bank: experiments.md, "S0: E1b, the no-pruning lab bank, pre-registered
# (3 Dec 2026)". E1's driver (../bank/run.sh) with N0 to N5 for R and B1 to B5, pruning off, and
# main's binaries; no E2. N0 first (the arena's and tables' reference), then N1 to N5; each run's
# readings follow its training. Every step is skipped when its result is already there, so the
# script can be stopped (the trainer saves on SIGTERM) and started again. Big files stay in the
# scratch directory; results go to $BANK_OUT while the bank runs and are copied into results/ at
# milestones (../bank/sync.sh).
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/77f79a2d-dda4-5e8e-8a51-ad8c27e8edb3/scratchpad
B=$SP/bank_np/bin/blueprint
L=$SP/bank_np/bin/lbr6
PY=$SP/venv/bin/python
REPO=/home/user/pokerscribe
RUNS=$SP/bank_np/runs
W=$(dirname "$(realpath "$0")")
OUT=${BANK_OUT:-$W/results}
mkdir -p "$OUT" "$RUNS" "$SP/bank_np/files"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }
REF=$RUNS/N0/strategy-64000000.bps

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
arena() { # name, candidate (at one seat among five N0)
  [ -f "$OUT/arena-$1.json" ] && return
  log "arena-$1"
  "$B" table-match --strategies "$REF,$2" --deals 400000 --seed 1301903 \
     --threads 4 --shared-randomness on --out "$OUT/arena-$1.json.tmp" > "$OUT/arena-$1.out" 2>&1
  mv "$OUT/arena-$1.json.tmp" "$OUT/arena-$1.json"
}
TABLES=(mixed stations nits tags lags maniacs fish247)
tables() { # name, candidate (against N0)
  local k t
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/tables-$1-$t.json" ] && continue
    log "tables-$1-$t"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "blueprint:$2" 6000 --base "blueprint:$REF" \
       --tables "$t" --seed $((1301910 + k)) --jobs 4 --save "$OUT/tables-$1-$t.json.tmp" \
       > "$OUT/tables-$1-$t.out" 2>&1)
    mv "$OUT/tables-$1-$t.json.tmp" "$OUT/tables-$1-$t.json"
  done
}
br6() { # name, file
  [ -f "$OUT/br6-$1.json" ] && return
  log "br6-$1"
  "$B" respond --strategy "$2" --out "$SP/bank_np/files/br6-$1.bps" --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > "$OUT/br6-$1.json.tmp" 2> "$OUT/br6-$1.err"
  mv "$OUT/br6-$1.json.tmp" "$OUT/br6-$1.json"
  rm -f "$SP/bank_np/files/br6-$1.bps"
}

for n in N0 N1 N2 N3 N4 N5; do
  train "$n"
  F=$RUNS/$n/strategy-64000000.bps
  lbr "widet-$n-1301909" "$F" 1301909 wide-t 3000
  lbr "widet-$n-1300911" "$F" 1300911 wide-t 3000
  lbr "fcpa6-$n-1301905" "$F" 1301905 fcpa6 20000
  lbr "fcpa6-$n-1301906" "$F" 1301906 fcpa6 20000
  if [ "$n" != N0 ]; then
    arena "$n" "$F"
    tables "$n" "$F"
  fi
  br6 "$n" "$F"
done
log "e1b-done"
