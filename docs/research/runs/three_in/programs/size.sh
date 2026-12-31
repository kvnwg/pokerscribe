#!/bin/bash
# Part 1 of ../README.md. L: the folder with base.bps, other.bps (files.sh) and bin/three_in. bash size.sh NAME ...
set -uo pipefail
L=${L:-$HOME/three}; T=${T:-4}; F="blueprint:$L/base.bps?map=1"; O="blueprint:$L/other.bps?map=1"; mkdir -p "$L/rows"
for n in "$@"; do case $n in
  strangers) set -- --others "$O" --seed 1321145 --hands 40000 --draws 8000;;
  copies)    set -- --others "$F" --seed 1321146 --hands 20000 --draws 8000;;
  long)      set -- --others "$O" --seed 1321147 --hands 2700 --draws 0 --judge 2000 --boards 400 --with 300,1000 --every 2;;
esac; "$L/bin/three_in" --file "$F" "$@" --threads "$T" > "$L/rows/$n.new" 2> "$L/rows/$n.err" && mv "$L/rows/$n.new" "$L/rows/$n.jsonl"; date -u; done
