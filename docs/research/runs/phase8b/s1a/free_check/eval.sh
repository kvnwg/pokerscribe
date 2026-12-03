#!/bin/bash
# S1a free check, the readings of declared.md, after train.sh. Each step writes its result in
# eval/ and is skipped if the result is already there (so the script can be started again: it
# was run in parts under `timeout`, the container's limit on a background command being 2 hours).
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/wt7/engine/target/release/blueprint
L=$SP/wt7/engine/target/release/lbr6
M=$SP/wt7/engine/target/release/examples/zz_snapmean
PY=$SP/venv/bin/python
W=$(dirname "$(realpath "$0")"); cd "$W"; mkdir -p eval files
until grep -q '"all":"done"' train.jsonl 2>/dev/null; do sleep 20; done
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> eval/steps.jsonl; }

I=$W/index/strategy-64000000.bps
A=$W/index_aa/strategy-64000000.bps
pts() { seq "$1" "$2" 64000000 | tr '\n' ' '; }
# The candidate and the variants, from the dense run's snapshots (the scratch mean).
declare -A VAR=( [C]="$(pts 20000000 4000000)" [cur]="64000000" [f32e8]="$(pts 32000000 8000000)"
                 [f32e2]="$(pts 32000000 2000000)" [f18e2]="$(pts 18000000 2000000)" [all]="$(pts 2000000 2000000)" )
for v in "${!VAR[@]}"; do
  [ -f files/dense-$v.bps ] || $M "$W/dense/strategy-64000000.bps" files/dense-$v.bps dense ${VAR[$v]} >> eval/variants.jsonl
done
cmp files/dense-all.bps dense/strategy-64000000.bps && echo '{"all_variant_is_the_trainers_file":true}' >> eval/variants.jsonl
C=$W/files/dense-C.bps

arena() { # name, candidate, deals, seed
  [ -f eval/arena-$1.json ] && return
  log "arena-$1"
  $B table-match --strategies "$I,$2" --deals "$3" --seed "$4" --threads 4 --shared-randomness on \
     --out eval/arena-$1.json > eval/arena-$1.out 2>&1
}
lbr() { # name, file, seed, settings, deals
  [ -f eval/lbr6-$1.json ] && return
  log "lbr6-$1"
  $L --against "blueprint:$2" --settings "$4" --deals "$5" --seed "$3" --threads 4 \
     --out eval/lbr6-$1.json --deal-rows eval/lbr6-$1.csv > eval/lbr6-$1.out 2>&1
}
arena C "$C" 400000 1301901
arena C-repeat "$C" 400000 1301902
arena A "$A" 400000 1301903
for f in I:$I C:$C A:$A; do
  lbr "fcpa6-${f%%:*}-1301905" "${f#*:}" 1301905 fcpa6 20000
  lbr "fcpa6-${f%%:*}-1301906" "${f#*:}" 1301906 fcpa6 20000
done
TABLES=(mixed stations nits tags lags maniacs fish247)
for k in 0 1 2 3 4 5 6; do
  t=${TABLES[$k]}; s=$((1301910 + k))
  [ -f eval/tables-C-$t.json ] && continue
  log "tables-C-$t"
  (cd $SP/wt11 && $PY tools/compare.py "blueprint:$C" 6000 --base "blueprint:$I" --tables $t --seed $s \
     --jobs 4 --save "$W/eval/tables-C-$t.json" > "$W/eval/tables-C-$t.out" 2>&1)
done
for v in cur f32e8 f32e2 f18e2 all; do
  arena "var-$v" "$W/files/dense-$v.bps" 200000 1301904
  lbr "fcpa6-var-$v-1301905" "$W/files/dense-$v.bps" 1301905 fcpa6 20000
done
for f in I:$I C:$C A:$A; do
  n=${f%%:*}
  [ -f eval/br6-$n.json ] && continue
  log "br6-$n"
  $B respond --strategy "${f#*:}" --out "files/br6-$n.bps" --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > eval/br6-$n.json.tmp 2> eval/br6-$n.err
  mv eval/br6-$n.json.tmp eval/br6-$n.json; rm -f "files/br6-$n.bps"
done
lbr "widet-I-1301909" "$I" 1301909 wide-t 3000
lbr "widet-C-1301909" "$C" 1301909 wide-t 3000
log done
