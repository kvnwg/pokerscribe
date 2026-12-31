#!/bin/bash
# gather.sh FOLDER: step 3's packs of every claude/* branch into FOLDER/blocks, whatever other jobs those branches had since. Only counts go on the screen, never a figure.
# A machine's next job takes the pack off its branch's tip, so for each branch the newest commit that still holds it counts. A block that two branches have must be the same to the byte.
set -euo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)"; TO=${1:?a folder outside the repository}; mkdir -p "$TO/blocks"; AT=docs/research/runs/council/drawn_types/rows
git fetch -q origin '+refs/heads/claude/*:refs/packs/claude/*'
for b in $(git for-each-ref --format='%(refname)' refs/packs/claude); do
  for f in $(git log --full-history --format= --name-only --diff-filter=AM "$b" -- $AT | sort -u); do
    for y in $(git log --full-history --format=%H "$b" -- "$f"); do git cat-file -e "$y:$f" 2>/dev/null && break; done
    new=$(mktemp -d); git show "$y:$f" | tar -xJ -C "$new"; n=0
    for x in "$new"/*.csv; do [ -e "$x" ] || continue; n=$((n + 1)); at=$TO/blocks/${x##*/}
      if [ -e "$at" ]; then cmp -s "$x" "$at" || echo "TWO DIFFERENT BLOCKS ${x##*/} (${b#refs/packs/})"; else cp "$x" "$at"; fi; done
    echo "$(basename "$f" .tar.xz): $n blocks, ${b#refs/packs/}"; rm -r "$new"
  done
done | sort -V
echo "together $(ls "$TO/blocks" | wc -l) of 441 blocks. How many sessions: python3 read.py --count $TO/blocks"
