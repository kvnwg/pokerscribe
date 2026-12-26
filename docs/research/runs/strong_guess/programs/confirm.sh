#!/bin/bash
# the confirming seed: the split rule (only=raises) in the seat; beside it today's search, known=0.01 with 20% and 5% "any hand"; and the split rule with 0 and 5%
cd /root/strong-guess; . ./arms.sh
while pgrep -f "split.sh 1319211" > /dev/null; do sleep 2; done
for t in B same formula amateur learned; do
  case $t in B) o="strong:$B";; same) o=strong:same;; *) o="$t:1316699";; esac
  [ -s rows/confirm-$t.jsonl ] || { ./truth7 "over:$KOPT&only=raises@$E0" "$o" 1319221 0 300 30 4 0.002 also "$OPT" "$KOPT" "streets=river&blind=0.05&known=0.01" reads "by=ours&blind=0" "by=ours&blind=0.05" > rows/part-confirm-$t 2> rows/confirm-$t.err && mv rows/part-confirm-$t rows/confirm-$t.jsonl; }
done
echo done
