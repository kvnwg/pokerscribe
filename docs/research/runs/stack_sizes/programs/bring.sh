#!/bin/bash
# "How much to bring" in ../README.md: today's council (and its told form) with 50, 100 and 200 blinds. Blocks that are files of their own; the same command goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder T=4 bash bring.sh STEP...
# two-own, two-all, five-own, five-all: PARTS (16) blocks of 25 sessions a kind, all three depths after each other in every block. strike: SETS (8) blocks of 4 sessions a depth.
# shallow: today's council over o50, o75 and o100, only if the plain files ask for it. PRACTICE=1: tiny blocks on practice cards, never counted.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; . "$(dirname "$0")/names.sh"; mkdir -p "$OUT"
OWN=drawn:20,35,50,70,85,95,100,100,100,105,115,130,160,200,250
FIT='agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02'
today() { echo "council:$L/$1.bps?$(words "$1")&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&$FIT"; }   # trim-rise-0.02
PARTS=${PARTS:-16}; EACH=25; SETS=${SETS:-8}; DEALS=300; WEAK=1321431; STRIKES=1321432; CARDS=(two-own:1321423 two-all:1321424 five-own:1321425 five-all:1321426 shallow:1321422)
[ -n "${PRACTICE:-}" ] && { PARTS=1; EACH=${PRACTICE}; SETS=1; DEALS=6; WEAK=1321454; STRIKES=1321455; CARDS=(two-own:1321452 two-all:1321452 five-own:1321452 five-all:1321452 shallow:1321452); }
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
block() { # name, seed, first session, the words of exam play
  local f="$OUT/$1.json" seed=$2 first=$3; shift 3; [ -s "$f" ] && return
  "$BIN/exam" play --seed "$seed" --sessions $EACH --first "$first" --threads "$T" --keep 1000000 "$@" > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || say "$f FAILED: $(tail -c 300 "$f.err")"
}
for step in "$@"; do
  stream=; for c in "${CARDS[@]}"; do [ "${c%%:*}" = "$step" ] && stream=${c#*:}; done
  case $step in
  two-*|five-*)
    for ((p = 0; p < PARTS; p++)); do for k in formula:1316672 amateur:1316673 learned:1316674; do kind=${k%%:*}; for d in 100 200 50; do
      case $step in two-*) table="mixed:2:$kind:$(depth s)"; arms="$(plain o100),$(today o100),$(today o100)&shared=off";; *) table=$kind; arms="$(plain o100),$(today o100)";; esac
      case $step in *-own) stacks=(--stacks $OWN --own $d);; *) stacks=(--stacks $d);; esac
      block "$step-$kind-$d-$(printf %03d $p)" "${k#*:}" $((p * EACH)) --stream "$stream" --table "$table" "${stacks[@]}" --arms "$arms"
    done; done; done;;
  shallow)
    for ((p = 0; p < 2 * PARTS; p++)); do for k in formula:1316672 amateur:1316673 learned:1316674; do
      block "$step-${k%%:*}-100-$(printf %03d $p)" "${k#*:}" $((p * EACH)) --stream "$stream" --table "${k%%:*}" --stacks 100 --arms "$(today o50),$(today o75),$(today o100)"
    done; done;;
  strike)
    for ((p = 0; p < SETS; p++)); do for d in 100 200 50; do f="$OUT/strike-$d-$(printf %03d $p)"; [ -s "$f.csv" ] && continue; x="$L/s$d.bps?$(words "s$d")"
      "$BIN/lone" --file "$L/o100.bps?$(words o100)" --strangers "$x;$x;$x;$x" --stack $d --council "salt=1&home=seat&pays=0.06&credit=900&$FIT" --names trim --seed $WEAK --strikes $STRIKES \
        --settings trap6,trap-all,fcpa6 --deals $DEALS --books 1 --first $((p * 4)) --sessions 4 --threads "$T" --out "$f-WAY.part" > "$f.txt" 2>&1 \
        && { mv "$f-trim.part.books" "$f.books"; mv "$f-trim.part" "$f.csv"; } || say "$f FAILED: $(tail -c 300 "$f.txt")"
    done; done;;
  *) echo "no step $step"; exit 1;;
  esac; say "counted $step"
done
