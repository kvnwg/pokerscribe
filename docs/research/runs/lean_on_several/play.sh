#!/bin/bash
# The rows of README.md here. FIVE, SECOND, SMALL, OUT: the files by name, as they sit in a chair; F2, S2: `second` and `small` as `lean-on=` wants them (FILE?tables=CARDS), HF2, HS2: the same two
# for the step, read as our own file is; M: the built strong_map; O: where the rows go.
#   play.sh NAME TABLE SEED HANDS [FIRST]      TABLE: outside, second or small. STREET=2: the turn, 1: the flop. ALONE=1: the forms of "Our own file alone" there, and nobody is asked for the step
set -eu
NAME=$1 TABLE=$2 SEED=$3 HANDS=$4 FIRST=${5:-0} STREET=${STREET:-3}
case $STREET in
  3) THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01" ON=river;;
  2) THINKS="streets=turn+river&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01" ON=turn;;
  1) THINKS="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01" ON=flop;;
esac
case $TABLE in
  outside) OTHERS=$OUT HELP="$HF2;$HS2;$FIVE" L="&lean-on=$F2&lean-on=$S2";;
  second) OTHERS=$SECOND HELP="$HS2;$FIVE" L="&lean-on=$S2";;
  small) OTHERS=$SMALL HELP="$HF2;$FIVE" L="&lean-on=$F2";;
esac
lean() { echo "over:$THINKS&lean=$1$2&lean-streets=$ON@$FIVE"; }
ALSO="$(lean 0.5 "$L");$(lean 0.5 "");$(lean 0.75 "$L")"; [ "$STREET" != 3 ] || ALSO="$(lean 0.25 "$L");$ALSO"      # the turn and the flop are judged by one share
[ "$STREET" != 1 ] || ALSO="$(lean 0.5 "$L");$(lean 0.75 "");$(lean 0.75 "$L")"
if [ -n "${ALONE:-}" ]; then HELP= ALSO="$(lean 0.75 "")"; [ "$STREET" != 3 ] || ALSO="$ALSO;$(lean 0.75 "$L");$(lean 1 "")"; fi
$M --file "$FIVE" --others "$OTHERS" --helpers "$HELP" --part two --from "$STREET" --to "$STREET" --first "$FIRST" --hands "$HANDS" --draws 1000 --seed "$SEED" --leads yes \
  --bot "over:$THINKS@$FIVE" --also "$ALSO" > "$O/$NAME.part" && mv "$O/$NAME.part" "$O/$NAME.jsonl"
