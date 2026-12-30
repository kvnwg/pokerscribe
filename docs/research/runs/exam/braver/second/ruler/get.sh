#!/bin/bash
# Unpacks every row in the repository that holds the ruler (or the room's price) and the plain chips. OUT=folder BRANCH=commit bash get.sh
set -e; D=docs/research/runs; cd "$(git rev-parse --show-toplevel)"; mkdir -p "$OUT/room" "$OUT/rows" "$OUT/rows-FOUR"; B=${BRANCH:-HEAD}
un(){ mkdir -p "$2"; git show "$B:$1" | tar xJ -C "$2"; }
for f in council/bold/rented/rows council/alone/rows council/bold/fielded/rows-lab exam/thinker/results/part-5/rows; do un $D/$f.tar.xz "$OUT/room/${f//\//_}"; done
for f in $(git ls-tree -r --name-only "$B" $D/council/alone/safer/rows); do un "$f" "$OUT/room/safer/$(basename "$f" .tar.xz)"; done
for k in rows rows-FOUR; do for f in $(git ls-tree -r --name-only "$B" $D/exam/thinker/kit/$k); do un "$f" "$OUT/$k/$(basename "$f" .tar.xz)"; done; done
for k in formula amateur learned; do git show "$B:$D/exam/thinker/results/part-6/big-$k.jsonl" > "$OUT/big-$k.jsonl"; done
