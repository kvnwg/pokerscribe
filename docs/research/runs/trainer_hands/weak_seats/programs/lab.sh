#!/bin/bash
# The weak seats' lab, step by step. $0, 4 cores, 15 GB of memory. Goes on where it stopped; a training that was cut off starts again.
#   lab.sh build                 today's judges from the commit this branch began at (as ../tremble/programs/pair.sh builds them), and this branch's programs into $W/bin
#   lab.sh cards                 the two card tables, the stranger, the evaluator's rows
#   lab.sh train NAME SEED KINDS CHANCE        one training of 12 minutes: NAME-time.bps. CHANCE may name free opponents too (0.1+one, 0.1+all)
#   lab.sh weak NAME...  and  lab.sh strong NAME...   the two halves of it: the weak kinds, and strangers with fcpa6 and off6
#   lab.sh gut NAME...           the players who go by feeling (engine/crates/gut), beside e0
#   lab.sh among NAME...         the strangers' part of `strong` alone
#   lab.sh attack SETTING NAME...   one attacker: fcpa6, off6, trap6 or wide-t
#   lab.sh council NAME KIND...  our best bot's council on the file, on the exam's sessions of these kinds: what it wins on top of the file, priced; 100 sessions, the BLOCKth hundred
#   lab.sh seen NAME...          how well trained the situations are that a file plays from at the weak tables (../tremble/programs/marks.patch, in a copy of the code)
#   lab.sh judge NAME...         each file beside e0, on the same cards: among strangers, at the weak kinds and the folk, against fcpa6
# Nothing else may run beside a training: it goes by the clock.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); W=${W:-/root/weak-lab}; T=4; BIN=$W/bin; O=$W/pilot; mkdir -p $BIN $O
SEC=${SEC:-720} EXPECTED=${EXPECTED:-9000000} DUEL=${DUEL:-400000} SESSIONS=${SESSIONS:-24000} FCPA=${FCPA:-100000}; SEED=1318055 WEAK=1316699 FOLK=1317850 GUT=1316655
R="read=never-all-in+near-all-in"; BASE=${BASE:-e0}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $W/steps.txt; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
step() { local f=$O/$1; shift; [ -s "$f" ] && return; "$@" > $O/one 2> $O/one.err && mv $O/one "$f" && log "$(basename "$f") done" || stop "$(basename "$f")" $O/one.err; }

build() {
  local S=$W/src0 X; [ -x $W/target/release/lbr6 ] || {
    rm -rf $S; mkdir -p $S; (cd $ROOT && git archive 2aaf51f5 engine docs/research/runs/exam/outside data) | tar x -C $S; X=$S/engine/crates/blueprint/examples
    cp $ROOT/docs/research/runs/audit_2026_12_23/programs/vec/vec_lab.rs $X/ && (cd $X && patch vec_lab.rs < $D/../../tremble/programs/duel.patch) && cp $D/../../tremble/programs/tremble_lab.rs $X/ \
      && (cd $S/engine && export CARGO_TARGET_DIR=$W/target && cargo build --release -p blueprint --example vec_lab --example tremble_lab && cargo build --release -p abstraction -p lbr6 --bins) || stop build /dev/null; }
  cp $W/target/release/{lbr6,abstraction-build} $W/target/release/examples/{vec_lab,tremble_lab} $BIN/
  (cd $ROOT/engine && cargo build --release -p council --example practise --example lab -p exam --example free_check) && cp $ROOT/engine/target/release/examples/{practise,free_check,lab} $BIN/ || stop build /dev/null
  log "built from $(cd $ROOT && git rev-parse --short HEAD)"
}
cards() {
  local k; for k in k20:1 k20s:1317628; do IFS=: read n s <<< $k; [ -s $W/$n/done ] && continue; rm -rf "${W:?}/$n"
    $BIN/abstraction-build build --buckets 20 --seed $s --threads $T --out $W/$n > $W/$n.txt 2>&1 || stop "cards $n" $W/$n.txt; cat $W/$n/{flop,turn,river}.abs | sha256sum | cut -c1-16 > $W/$n/done; log "card tables $n: $(cat $W/$n/done)"; done
  for k in k20 k20s; do echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$W/$k\",\"training\":{\"seed\":1,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > $W/$k.json; done
  [ -s $W/S.txt ] || { $BIN/tremble_lab $W/k20s.json 1318046 0 plain $EXPECTED 0 660 $W/S > $W/S.part 2> $W/S.err && mv $W/S.part $W/S.txt && log "S trained: $(cat $W/S.txt)" || stop S $W/S.err; }; rm -f $W/S-time.marks
  [ -s $W/k20s.rows ] || { duel $W/S-time.bps 4 0 1318340 $W/try > $W/rows.txt 2>&1; [ -s $W/k20s.rows ] || stop rows $W/rows.txt; log "rows"; }
}
duel() { $BIN/vec_lab duel --spec $W/k20.json --rows $W/k20.rows --second $W/k20s --second-rows $W/k20s.rows --pairs "$1:$W/S-time.bps@2" --deals $2 --from $3 --seed $4 --each $5; }
train() { [ -s $O/$1.txt ] && return; $BIN/practise $W/k20.json $2 $3 $4 $EXPECTED 0 $SEC $O/$1 > $O/$1.part 2> $O/$1.err && mv $O/$1.part $O/$1.txt && log "$1 trained: $(cat $O/$1.txt)" || stop "training $1" $O/$1.err; }
judge() { weak "$@"; strong "$@"; log "judged: $*"; }
strong() { among "$@"; attack fcpa6 $BASE "$@"; attack off6 $BASE "$@"; }
among() {
  local x i P
  for x in $BASE "$@"; do [ -s $O/duel-$x.done ] && continue; P=()
    for i in 0 1 2 3; do duel $O/$x-time.bps $((DUEL / 4)) $((i * DUEL / 4)) $SEED $O/duel-$x > $O/d.$x.$i 2>&1 & P+=($!); done
    for i in "${P[@]}"; do wait $i || stop "among strangers $x" $O/d.$x.0; done; date -u > $O/duel-$x.done; log "$x among strangers done"; done
}
attack() { # an attacker's setting (fcpa6, off6, wide-t), files; DEALS of its own if set
  local s=$1 x; shift; for x in "$@"; do step $s-$x-time.txt $BIN/lbr6 --against "blueprint:$O/$x-time.bps?$R" --settings $s --play "blueprint:$W/S-time.bps?$R" --deals ${DEALS:-$FCPA} --seed $((SEED + 1)) --players 6 --threads $T --out $O/$s-$x-time.json --deal-rows $O/$s-$x-time.csv; done
}
gut() {
  local x files="$BASE-time=$O/$BASE-time.bps"; for x in "$@"; do files="$files,$x-time=$O/$x-time.bps"; done
  step weak-gut.$(echo "$*" | tr ' ' +).json $BIN/free_check --files "$files" --tables $W/k20 --at gut --seed $GUT --sessions $SESSIONS --threads $T
}
weak() {
  local x t files g
  files="$BASE-time=$O/$BASE-time.bps"; for x in "$@"; do files="$files,$x-time=$O/$x-time.bps"; done; g=$(echo "$*" | tr ' ' +)
  for t in formula amateur learned; do step weak-$t.$g.json $BIN/free_check --files "$files" --tables $W/k20 --at $t --seed $WEAK --sessions $SESSIONS --threads $T; done
  step weak-folk.$g.json $BIN/free_check --files "$files" --tables $W/k20 --at folk --seed $FOLK --sessions $SESSIONS --threads $T
}
seen() {
  local S=$W/src-seen t x files g f; [ -x $BIN/free_check_seen ] || {
    rm -rf $S; mkdir -p $S; (cd $ROOT && git archive HEAD engine data) | tar x -C $S; (cd $S && patch -p1 < $D/../../tremble/programs/marks.patch) \
      && (cd $S/engine && CARGO_TARGET_DIR=$W/target-seen cargo build --release -p exam --example free_check) && cp $W/target-seen/release/examples/free_check $BIN/free_check_seen || stop "build seen" /dev/null; }
  files=$(for x in "$@"; do printf ',%s=%s' $x $O/$x-time.bps; done); g=$(echo "$*" | tr ' ' +)
  for t in formula amateur learned folk; do f=$O/seen-$t.$g.txt; [ -s $f ] && continue
    $BIN/free_check_seen --files "${files#,}" --tables $W/k20 --at $t --seed $([ $t = folk ] && echo $FOLK || echo $WEAK) --sessions ${SEEN:-1200} --threads $T > $O/seen.one 2> $O/seen.one.err || stop "seen $t" $O/seen.one.err
    grep '"marks"' $O/seen.one.err > $f && log "$(basename $f) done" || stop "seen $t" $O/seen.one.err; done
}
council() {
  local x=$1 t w f how; shift; how=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['options'])" $D/../../../exam/outside/council-pays-first.json)
  for t in "$@"; do w=$WEAK; [ $t = folk ] && w=$FOLK
    f=$O/council-$t.$x.${BLOCK:-0}; [ -s $f.csv ] && continue
    $BIN/lab --file "$O/$x-time.bps?tables=$W/k20&$R&map=1" --arms "$how" --table $t --tables $w --seed $w --first $((100 * ${BLOCK:-0})) --sessions 100 --price 60 --threads $T --out $O/one.csv > $f.txt 2>&1 \
      && mv $O/one.csv $f.csv && log "council on $x at $t, block ${BLOCK:-0}" || stop "council $x $t" $f.txt; done
}
"$@"
