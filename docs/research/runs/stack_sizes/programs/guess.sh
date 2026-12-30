#!/bin/bash
# What a stranger's file does to the notes at stacks it wasn't made for (README.md, "The third answer and a shelf"). Notes alone, practice cards 1,320,780. $0.
#   L=folder of train.sh BIN=target/release OUT=folder [T=threads] [N=sessions] bash guess.sh STACKS...    e.g. 50 100 drawn:50,100
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; . "$D/names.sh"; mkdir -p "$OUT"
COUNCIL=$(whole x | sed 's/^[^|]*map=1&//; s/|.*//')
shelf() { local f; for f in "${@:2}"; do plain "$f"; done > "$OUT/$1.shelf"; }
shelf ours o50 o100; shelf theirs s50 s100
for stacks in "$@"; do for five in "strong:shelf:$OUT/theirs.shelf" formula amateur learned; do
  out="$OUT/guess-${stacks//[:,]/-}-${five%%:*}.txt"; [ -s "$out" ] && continue
  "$BIN/examples/guess_look" --us "council:shelf:$OUT/ours.shelf?$COUNCIL&moves=off" --guess "$L/s100.bps?$(words s100)" --shelf "$L/s50.bps?$(words s50);$L/s100.bps?$(words s100)" \
    --five "$five" --stacks "$stacks" --seed 1320780 --first "${FIRST:-0}" --sessions "${N:-16}" --threads "${T:-2}" > "$out.part" 2>&1 && mv "$out.part" "$out" || { cat "$out.part"; exit 1; }
done; done
