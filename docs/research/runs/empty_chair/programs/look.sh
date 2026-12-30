#!/bin/bash
# What our bots do with empty chairs (../README.md, "What happens today"). $0, about ten minutes, 4 cores.
#   FILE=five.bps CARDS=k200 MEND=five.patch BIN=target/release/examples OUT=folder bash look.sh [ask] [sit]
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); mkdir -p "${OUT:?}"; . "$D/bots.sh"
for part in ${*:-ask sit}; do case $part in
ask) "${BIN:?}/chair_look" ask file="$file" mended="$mended" thinking="$thinking" council="$council" best="$best" < "$D/hands.txt" > "$OUT/hands.txt" 2> "$OUT/hands.err";;
sit) : > "$OUT/sessions.txt"
  for n in 6 5 4 3 2; do for bot in file mended council; do "$BIN/chair_look" sit "$bot=${!bot}" $n formula 20 300 1320911 >> "$OUT/sessions.txt" 2>> "$OUT/sessions.err"; done; done
  for n in 6 5 4 3 2; do for bot in thinking best; do "$BIN/chair_look" sit "$bot=${!bot}" $n formula 1 100 1320911 >> "$OUT/sessions.txt" 2>> "$OUT/sessions.err"; done; done;;
esac; done
