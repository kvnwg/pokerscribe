#!/bin/bash
# Part 2 of ../README.md, on lab files or on the real one. $0, one machine with 4 cores. The same line goes on after a stop.
#   N=1000/2000 bash play.sh ROW:FIRST:COUNT ...       ROW: strangers or copies; FIRST and COUNT: table numbers, 20 hands each
# L: the folder with base.bps, other.bps (made by files.sh) and bin/forks. FILE and OTHER: other files, with ?tables= if they need it. SEED: practice.
set -uo pipefail
L=${L:-$HOME/three}; T=${T:-4}; N=${N:?rounds of a flop and of a turn, 1000/2000}; OUT=${OUT:-$L/rows}; mkdir -p "$OUT"
F="blueprint:${FILE:-$L/base.bps?map=1}"; O="blueprint:${OTHER:-$L/other.bps?map=1}"
bot() { echo "free:yardstick:two=off&before=0&many=$N/0$1@$F"; }
ARMS="$(bot ''),$(bot '&blind=0.2'),$(bot '&known=0.01'),$(bot '&blind=0.2&known=0.01')"
for piece in "$@"; do IFS=: read -r row first count <<< "$piece"
  case $row in strangers) TABLE="strong:$O"; S=1321151;; copies) TABLE=strong:same; S=1321152;; *) echo "strangers or copies"; exit 1;; esac
  f="$OUT/$row-$first-$count.jsonl"; [ -s "$f" ] && continue
  # In small steps, so that a stop costs little.
  for ((n = first; n < first + count; n += 40)); do
    c=$((first + count - n < 40 ? first + count - n : 40)); g="$OUT/$row-part-$n-$c.jsonl"; [ -s "$g" ] && continue
    "$L/bin/forks" --plain "$F" --arms "${ARMSET:-$ARMS}" --table "$TABLE" --seed "${SEED:-$S}" --hands 20 --first $n --count $c --pairs "${PAIRS:-1000}" --ways own,all --each no --threads "$T" > "$g.new" 2> "$g.err" && mv "$g.new" "$g" && rm -f "$g.err" || { echo "$(date -u +%FT%TZ) $piece FAILED at $n: $(tail -c 300 "$g.err")"; exit 1; }
  done
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
done
