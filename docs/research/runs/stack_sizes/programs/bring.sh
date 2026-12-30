#!/bin/bash
# "How much to bring" in ../README.md: today's council (and its told form) with 50, 100 and 200 blinds. Blocks that are files of their own; the same command goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder T=4 bash bring.sh STEP...
# two-own, two-all, five-own, five-all: 200 sessions a kind and depth in PARTS (8) blocks (two-*: half as many, twice as long), all three depths in every block; the told form plays in two-own alone. strike: SETS (5) blocks of 4 sessions a depth.
# shallow: today's council over o100, o50 and o75, everybody with 100 blinds, twice as many blocks; its first half is five-all's row for 100. PRACTICE=2: blocks of two sessions on practice cards, never counted.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; . "$(dirname "$0")/names.sh"; mkdir -p "$OUT"
OWN=drawn:20,35,50,70,85,95,100,100,100,105,115,130,160,200,250
PARTS=${PARTS:-8}; EACH=25; SETS=${SETS:-5}; DEALS=300; WEAK=1321431; STRIKES=1321432; CARDS=(two-own:1321423 two-all:1321424 five-own:1321425 five-all:1321422 shallow:1321422)
[ -n "${PRACTICE:-}" ] && { PARTS=1; EACH=${PRACTICE}; SETS=1; DEALS=6; WEAK=1321454; STRIKES=1321455; CARDS=(two-own:1321452 two-all:1321452 five-own:1321452 five-all:1321452 shallow:1321452); }
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
block() { # name, seed, first session, sessions, the words of exam play
  local f="$OUT/$1.json" seed=$2 first=$3 each=$4; shift 4; [ -s "$f" ] && return
  "$BIN/exam" play --seed "$seed" --sessions "$each" --first "$first" --threads "$T" --keep 1000000 "$@" > "$f.part" 2> "$f.err" && mv "$f.part" "$f" && rm -f "$f.err" || say "$f FAILED: $(tail -c 300 "$f.err")"
}
for step in "$@"; do
  stream=; for c in "${CARDS[@]}"; do [ "${c%%:*}" = "$step" ] && stream=${c#*:}; done
  case $step in
  two-*|five-*)
    parts=$PARTS each=$EACH; [[ $step == two-* && -z "${PRACTICE:-}" ]] && { parts=$((PARTS / 2)); each=$((2 * EACH)); }        # their table takes 45 seconds to open
    for ((p = 0; p < parts; p++)); do for k in formula:1316672 amateur:1316673 learned:1316674; do kind=${k%%:*}; for d in 100 200 50; do
      case $step in two-*) table="mixed:2:$kind:$(depth s)";; *) table=$kind;; esac
      arms="$(plain o100),$(today o100)"; [ "$step" = two-own ] && arms="$arms,$(today o100)&shared=off"; [ "$step-$d" = five-all-100 ] && continue
      case $step in *-own) stacks=(--stacks $OWN --own $d);; *) stacks=(--stacks $d);; esac
      block "$step-$kind-$d-$(printf %03d $p)" "${k#*:}" $((p * each)) $each --stream "$stream" --table "$table" "${stacks[@]}" --arms "$arms"
    done; done; done;;
  shallow)
    for ((p = 0; p < 2 * PARTS; p++)); do for k in formula:1316672 amateur:1316673 learned:1316674; do
      block "five-all-${k%%:*}-100-$(printf %03d $p)" "${k#*:}" $((p * EACH)) $EACH --stream "$stream" --table "${k%%:*}" --stacks 100 --arms "$(plain o100),$(today o100),$(today o50),$(today o75)"
    done; done;;
  strike)
    for ((p = 0; p < SETS; p++)); do for d in 100 200 50; do f="$OUT/strike-$d-$(printf %03d $p)"; [ -s "$f-trim.csv" ] && continue; x="$L/s$d.bps?$(words "s$d")"
      "$BIN/lone" --file "$L/o100.bps?$(words o100)" --strangers "$x;$x;$x;$x" --stack $d --council "salt=1&home=seat&pays=0.06&credit=900&$FIT" --names trim --seed $WEAK --strikes $STRIKES \
        --settings trap6,trap-all,fcpa6 --deals $DEALS --books 1 --first $((p * 4)) --sessions 4 --threads "$T" --out "$f-WAY.csv" > "$f.txt" 2>&1 || say "$f FAILED: $(tail -c 300 "$f.txt")"
    done; done;;
  *) echo "no step $step"; exit 1;;
  esac; say "counted $step"
done
