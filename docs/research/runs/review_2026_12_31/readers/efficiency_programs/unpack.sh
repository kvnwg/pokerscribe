#!/bin/bash
# Unpacks the exam rows that the programs here read (each archive into its own folder) into /tmp/exam-rows. About 430 MB. Run it, and the programs, from the repository's root.
set -e
R=docs/research/runs/exam
for pair in "told $R/told/rows" "braver $R/braver/rows" "four $R/thinker/kit/rows-FOUR" "c $R/thinker/kit/rows"; do
  set -- $pair
  for a in "$2"/*.tar.xz; do d="/tmp/exam-rows/$1/$(basename "$a" .tar.xz)"; mkdir -p "$d"; tar --no-same-owner -xJf "$a" -C "$d"; done
done
