#!/bin/bash
# The rows of README.md here, "What an enemy makes of it": real rivers of two worked out over every hand, no luck in them: what today's thinking and the leaning ones win from who sits there, and what somebody
# wins from each of them who knows the whole way of playing. Names as in play.sh; TRUTH: the built `truth`.
#   enemy.sh NAME TABLE SEED HANDS [FIRST]      TABLE: outside, second or small. HANDS and FIRST: whole thousands (a line for each thousand hands). ALONE=1: the other forms, lean 0.5 and 0.75 on `five` alone, 0.6 and 0.4 on all files
set -eu
NAME=$1 TABLE=$2 SEED=$3 HANDS=$4 FIRST=${5:-0}; EACH=${EACH:-1000}
THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
case $TABLE in
  outside) OTHERS=$OUT L="&lean-on=$F2&lean-on=$S2";;
  second) OTHERS=$SECOND L="&lean-on=$S2";;
  small) OTHERS=$SMALL L="&lean-on=$F2";;
esac
lean() { echo "over:$THINKS&lean=$1$2@$FIVE"; }
if [ -n "${ALONE:-}" ]; then ALSO=("$(lean 0.5 "")" "$(lean 0.75 "")" "$(lean 0.6 "$L")" "$(lean 0.4 "$L")"); else ALSO=("$(lean 0.5 "$L")" "$(lean 0.75 "$L")"); fi
$TRUTH attack "over:$THINKS@$FIVE" "strong:$OTHERS" "$SEED" $((FIRST / EACH)) $((HANDS / EACH)) "$EACH" 4 also "${ALSO[@]}" > "$O/$NAME.part" && mv "$O/$NAME.part" "$O/$NAME.jsonl"
