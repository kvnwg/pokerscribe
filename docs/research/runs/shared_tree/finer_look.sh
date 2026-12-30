#!/bin/bash
# FINER_FIVE.md's looks, in one command. It fetches the unread rows of all machines, counts the complete sets, and reads each look once (results/finer_look1.txt, finer_answer.txt).
#   bash finer_look.sh count      how many sets and known steps are in, opens no figure
#   bash finer_look.sh look1      the early look: 5 sets and a known step at least
#   bash finer_look.sh early      after look 1: the files after 7 million rounds (results/finer_early.txt)
#   bash finer_look.sh light      the same with the manager's rule on M: 5 complete sets, or from 17:15 UTC on 3 (results/finer_light.txt)
#   bash finer_look.sh turn       "Turn alone": 5 sets, or from 17:00 UTC on 4 (results/finer_turn.txt)
#   bash finer_look.sh look2      the last reading: all 8 sets, or from 17:05 UTC on those that are complete
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); X=${X:-$HOME/finer-look}; R=${R:-$D/results}; MINE=${MINE:-$HOME/shared-lab/fine}; mkdir -p "$X" "$R"; cd "$ROOT"
outs=("$MINE/out")
for x in 2:next-tree-lines-2 3:next-tree-lines-3 4:next-tree-lines-4 2-set-2:shared-tree-lines-3 3-set-2:shared-tree-lines-3; do
  name="fine-${x%%:*}"; branch="claude/${x#*:}"; git fetch -q origin "$branch"; at="FETCH_HEAD:docs/research/runs/shared_tree/lines/$name/out.tar.xz"
  git cat-file -e "$at" 2> /dev/null || continue
  rm -rf "${X:?}/$name"; mkdir -p "$X/$name"; git cat-file blob "$at" | tar xJ -C "$X/$name"; outs+=("$X/$name/out")
done
read -r sets known <<< "$(python3 -I "$D/finer_five.py" count "${outs[@]}")"; echo "$sets sets, $known known steps"
case $1 in
  count) exit 0;;
  look1) said="$R/finer_look1.txt"; args=(look1);;
  early) said="$R/finer_early.txt"; args=(early);;
  light) said="$R/finer_light.txt"; args=(light); n=$(ls $(printf '%s/learned-early-*.jsonl ' "${outs[@]}") 2> /dev/null | wc -l)
    [ "$n" -ge 5 ] || { [ "$n" -ge 3 ] && [ "$(date -u +%H%M)" -ge 1715 ]; } || { echo "$n sets with early files: too early"; exit 1; };;
  turn) said="$R/finer_turn.txt"; args=(turn); n=0; for o in "${outs[@]}"; do for f in "$o"/learned-turn-*.jsonl; do [ ! -s "$f" ] || n=$((n + 1)); done; done
    [ "$n" -ge 5 ] || { [ "$n" = 4 ] && [ "$(date -u +%H%M)" -ge 1700 ]; } || { echo "$n sets with the turn alone: too early"; exit 1; };;
  look2) said="$R/finer_answer.txt"; [ "$sets" = 8 ] || [ "$(date -u +%H%M)" -ge 1705 ] || { echo "too early"; exit 1; }
    before=0; [ ! -s "$R/finer_look1.txt" ] || before=$(head -1 "$R/finer_look1.txt" | cut -d' ' -f1); args=(look2 "$before");;
esac
[ ! -s "$said" ] || { echo "read already:"; cat "$said"; exit 0; }
python3 -I "$D/finer_five.py" "${args[@]}" "${outs[@]}" > "$said.part"; mv "$said.part" "$said"; date -u +%T; cat "$said"
