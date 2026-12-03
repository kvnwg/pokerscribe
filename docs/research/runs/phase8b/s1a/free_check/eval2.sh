#!/bin/bash
# S1a free check part 2 (declared2.md): post-hoc variants, run beside eval.sh's BR6 (4 cores
# shared). Resumable as eval.sh.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/wt7/engine/target/release/blueprint
L=$SP/wt7/engine/target/release/lbr6
M=$SP/wt7/engine/target/release/examples/zz_snapmean
W=$(dirname "$(realpath "$0")"); cd "$W"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> eval/steps.jsonl; }
I=$W/index/strategy-64000000.bps
pts() { seq "$1" "$2" 64000000 | tr '\n' ' '; }
declare -A VAR=( [f4e4]="$(pts 4000000 4000000)" [f8e8]="$(pts 8000000 8000000)" )
for v in f4e4 f8e8; do
  [ -f files/dense-$v.bps ] || $M "$W/dense/strategy-64000000.bps" files/dense-$v.bps dense ${VAR[$v]} >> eval/variants.jsonl
done
arena() {
  [ -f eval/arena-$1.json ] && return
  log "arena-$1"
  $B table-match --strategies "$I,$2" --deals "$3" --seed "$4" --threads 4 --shared-randomness on \
     --out eval/arena-$1.json > eval/arena-$1.out 2>&1
}
lbr() {
  [ -f eval/lbr6-$1.json ] && return
  log "lbr6-$1"
  $L --against "blueprint:$2" --settings "$4" --deals "$5" --seed "$3" --threads 4 \
     --out eval/lbr6-$1.json --deal-rows eval/lbr6-$1.csv > eval/lbr6-$1.out 2>&1
}
for v in f4e4 f8e8; do
  arena "var-$v" "$W/files/dense-$v.bps" 200000 1301904
  lbr "fcpa6-var-$v-1301905" "$W/files/dense-$v.bps" 1301905 fcpa6 20000
done
for v in f4e4 f8e8 all; do
  lbr "fcpa6-var-$v-1301906" "$W/files/dense-$v.bps" 1301906 fcpa6 20000
done
log done2
