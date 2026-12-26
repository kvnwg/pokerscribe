#!/bin/bash
# The measurements of README.md, in steps; the same command goes on after a stop. $0, offline. 4 cores, nothing else heavy beside it.
#   build                      the two programs (the planner's own program with this study's seeds let in is a copy that isn't kept)
#   strikes NAME WHO [SLOTS]   V0 or V2, and trap6, fcpa6, off6, wide-t: 300 hands a slot at five open councils; NAME plain: the same cards at five plain files
#                              SECOND=3: two attackers, three places apart, at four councils; the rows are called pairV2_... and pairplain_...
#   payers                     what the books of five shut councils get from three ways of paying
#   weak KIND FIRST COUNT      both councils without a price at one weak kind; BILL=1: with the bill of every hand (ten times slower), into OUT/billed
#   among NAME KIND WHO SLOTS  the attacker with one council (or, NAME plain, one file) and four weak players of that kind
#   two NAME KIND SESSIONS     two councils among four weak players: how sure each becomes that the other one is no council
# FILE, TABLES: the lab file and its card groups. OUT: a folder outside the repository. TARGET: cargo's.
set -uo pipefail
: "${FILE:?}" "${TABLES:?}" "${OUT:?}" "${TARGET:?}"
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2> /dev/null); C=$R/engine/crates/council/examples; X=$TARGET/release/examples; T=${T:-4}
F="$FILE?tables=$TABLES&read=never-all-in+near-all-in&map=1"; mkdir -p "$OUT"/{strikes,payers,weak,billed}
V0='salt=1&home=seat'; V2='salt=1&home=seat&agree=off&bluffs=agree'
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
case "${1:?}" in
build)
  sed 's/assert!(council::is_ours(seed),/assert!(council::is_ours(seed) || (1_318_841..=1_318_880).contains(\&seed),/' "$C/planner.rs" > "$C/payers_copy.rs"
  (cd "$R/engine" && CARGO_TARGET_DIR=$TARGET cargo build --release -p council --example bill --example payers_copy); rm -f "$C/payers_copy.rs";;
strikes)
  n=$2; w=$3; s=${4:-16}
  if [ "$n" = plain ]; then "$X/bill" plain --file "$F" --who $w --slots $s --parts 1 --hands ${HANDS:-300} --seed ${SEED:-1318842} --threads $T --second ${SECOND:-0} --to "$OUT/strikes" --name ${SECOND:+pair}plain
  else "$X/bill" strikes --file "$F" --council "${!n}" --who $w --slots $s --parts 1 --hands ${HANDS:-300} --warm ${WARM:-1318841} --seed ${SEED:-1318842} --threads $T --second ${SECOND:-0} --to "$OUT/strikes" --name ${SECOND:+pair}$n; fi && log "strikes $n $w $s";;
among|two)
  k=$3; case $k in formula) l=TDR;; amateur) l=GTD;; learned) l=GR;; *) l=;; esac
  t=1316671; [ $k = folk ] && t=1317849; x=${l:+&kinds=$l}; n=$2; c=$n; [ $n = plain ] && c=V2; mkdir -p "$OUT/$1"
  if [ $1 = two ]; then "$X/bill" two --file "$F" --council "${!c}$x" --name $n --table $k --tables $t --seed ${SEED:-1318846} --sessions $4 --hands ${HANDS:-300} --threads $T --to "$OUT/two"
  else "$X/bill" $([ $n = plain ] && echo plain || echo strikes) --file "$F" --council "${!c}$x" --who $4 --among $k --tables $t --slots $5 --parts 1 --hands ${HANDS:-300} --warm ${WARM:-1318845} --seed ${SEED:-1318844} --threads $T --to "$OUT/among" --name ${n}_$k; fi && log "$*";;
payers)
  "$X/payers_copy" --file "$F" --books 0 --who ${WHO:-trap6,books:trap6:0.5,books:trap6:1} --seed ${SEED:-1318843} --sessions ${2:-120} --hands ${HANDS:-300} --threads $T --to "$OUT/payers" && log "payers";;
weak)
  k=$2; case $k in formula) s=1318851 l=TDR;; amateur) s=1318852 l=GTD;; learned) s=1318853 l=GR;; gut) s=1318854 l=;; folk) s=1318855 l=;; esac
  t=1316671; [ $k = folk ] && t=1317849; x=${l:+&kinds=$l}
  "$X/bill" weak --file "$F" --council "$V0$x,$V2$x" --name V0,V2 --table $k --tables $t --seed ${SEED:-$s} --first $3 --sessions $4 --hands ${HANDS:-300} --threads $T --bill ${BILL:-0} --to "$OUT/$([ ${BILL:-0} = 1 ] && echo billed || echo weak)" && log "weak $k $3 $4";;
esac
