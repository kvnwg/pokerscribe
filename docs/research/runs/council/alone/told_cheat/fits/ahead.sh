#!/bin/bash
# ahead.sh FILL OUT PLANS: the same plans at the told form of the exam of 30 December, which plans ahead, and at that form without planning; beside them who takes all at the told council alone (README.md, "Corrections", 20:23 UTC).
# From outside: FULL, SMALL, SECOND, TOLD as in fits.sh; PASSES of 8 evenings. FILL: fill.rs of this branch on the engine of main at 7a16104f1.
set -uo pipefail
B=${1:?}; O=${2:?}; P=${3:?}
FORM="${TOLD%&rise=0.04&shared=off}&shared=off&rise=0&door=0.02&fits=10:0.3&shout=1"
for pass in ${PASSES:-0 1 2}; do for way in second:D:ahead second:D:still second:0:still small:G:ahead small:G:still small:0:still; do IFS=: read -r at kind form <<< "$way"
  [ $at = small ] && x=$SMALL first=0 || x=$SECOND first=1000
  to=$O/$form/$at/$pass; [ -e "$to/$kind.done" ] && continue; mkdir -p "$to"
  case $kind$form in 0*) set -- "$TOLD" --sample 8 --who fits:trap-quiet:0:G;; *ahead) set -- "$FORM&ahead=12:2&trust=10:0.3" --sample 2 --thinks "$FORM";; *) set -- "$FORM" --sample 8;; esac
  [ $kind = 0 ] || set -- "$@" --who fits:trap-quiet:plan:$kind --plan "$P/plan-$at-$kind.txt"
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --seed "${SEED:-1321672}" --first $((first + 8 * pass)) --sessions 8 --council "$@" --to "$to" >> "$to/said.txt" 2>&1 < /dev/null && touch "$to/$kind.done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; echo "all played"
