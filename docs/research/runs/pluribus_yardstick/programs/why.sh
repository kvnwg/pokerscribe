#!/bin/bash
# Why was `full` behind the yardstick face to face? The same table numbers as the first look (opened already, so this explains and judges nothing). $0.
#   FORKS=... BIG=... OUT=folder  bash why.sh        needs `told=` with a name of its own (%26 and %40, engine/crates/search/src/over.rs)
# among-yards: `full` told how the yardsticks really play, and `full` without its 20% "any hand". among-ours: the yardstick playing its average everywhere.
set -uo pipefail
FORKS=${FORKS:?}; OUT=${OUT:?}; BIG=${BIG:?}; mkdir -p "$OUT"
HOW="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000"
YARD="yardstick:@$BIG"; THEM=$(sed 's/&/%26/g; s/@/%40/g' <<< "$YARD")
play() {     # ROW TABLE SEED ARMS FIRST COUNT
  f="$OUT/$1-$5.jsonl"; touch "$f"
  "$FORKS" --plain "$BIG" --arms "$4" --table "bot:$2" --seed "$3" --hands 20 --first "$5" --count "$6" --pairs 1000 --ways own,all --threads "${T:-4}" --done "$f" >> "$f" 2> "$f.err" || { echo "$1 FAILED: $(tail -1 "$f.err" | cut -c1-200)"; exit 1; }
  echo "$(date -u +%FT%TZ) $1 from $5 done"
}
while read -r first yards ours; do
  play why-yards "free:$YARD" 1319135 "over:$HOW&told=$THEM@$BIG,over:$HOW@$BIG" "$first" "$yards"
  play why-ours "over:$HOW&blind=0.2@$BIG" 1319136 "free:yardstick:play=average/average@$BIG" "$first" "$ours"
done <<< "${BLOCKS:-500 131 131
0 40 30}"
