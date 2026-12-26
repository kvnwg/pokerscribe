#!/bin/bash
# Everything that LAST_WORD.md needs, in one command. It fetches the unread rows, reads each test once and keeps what it said in results/.
#   bash last_word.sh five                                    five's long test, points 1 to 4 (results/five_long.txt), when machines 2, 3 and 4 have attacked it
#   bash last_word.sh habits                                  point 5 (results/habits.txt)
#   bash last_word.sh chance "strangers=+0.90±0.16 formula=... amateur=... learned=..."      the finer cards and the exam's chance (results/chance.txt)
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); X=${X:-$HOME/last-word}; KIT=${KIT:-$HOME/kit}; R=${R:-$D/results}; mkdir -p "$X" "$R"; cd "$ROOT"
said="$R/$([ "$1" = five ] && echo five_long || echo "$1").txt"; [ ! -s "$said" ] || { echo "read already:"; cat "$said"; exit 0; }
outs=(); rows=()
for m in 2 3 4; do git fetch -q origin "claude/next-tree-lines-$m"; from="FETCH_HEAD:docs/research/runs/shared_tree/lines/five-$m"; mkdir -p "$X/five-$m/habits"
  git cat-file blob "$from/out.tar.xz" | tar xJ -C "$X/five-$m"; outs+=("$X/five-$m/out")
  [ "$1" != habits ] || { git cat-file blob "$from/habits/rows.tar.xz" | tar xJ -C "$X/five-$m/habits"; rows+=("$X/five-$m/habits"); }
  [ -s "$X/five-$m/out/wide-t-five.csv" ] || { echo "machine $m isn't through"; exit 1; }
done
case $1 in
  five) TREE=five python3 -I "$D/decide.py" read "${outs[@]}";;
  habits) python3 -I "$D/habits_long.py" "${rows[@]}";;
  chance) TREE=five python3 -I "$D/last_word.py" "$KIT" finer="$2" "${outs[@]}";;
esac > "$said.part"
mv "$said.part" "$said"; echo "$(date -u +%T)"; cat "$said"
