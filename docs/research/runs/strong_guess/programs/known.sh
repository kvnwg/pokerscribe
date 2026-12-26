#!/bin/bash
# known.sh LABEL SEED NUMBERS ARMS TABLE...: guesses beside the search that keeps to the file's own moves (known=0.01), and beside them today's search and the truth without that.
cd /root/strong-guess; . ./arms.sh; l=$1 s=$2 n=$3 a=$4; shift 4
for t in "$@"; do
  more=
  case $t in B) o="strong:$B"; more="by=ours+solve&blind=0 by=solve&blind=0";; same) o=strong:same;; S) o="strong:$S";; *) o="$t:1316699";; esac
  [ -s rows/$l-$t.jsonl ] || { ./truth5 "over:$KOPT@$E0" "$o" $s 0 $n 30 4 0.002 also "$OPT" told "$OPT" solver "$SOLVER" reads $a $more > rows/part-$l-$t 2> rows/$l-$t.err && mv rows/part-$l-$t rows/$l-$t.jsonl; }
done
