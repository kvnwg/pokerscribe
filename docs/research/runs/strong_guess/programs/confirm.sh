#!/bin/bash
# the confirming seed: 5% (and none) beside known=0.01
cd /root/strong-guess; . ./arms.sh
while pgrep -f queue4.sh > /dev/null; do sleep 2; done
for t in B same formula amateur learned; do
  case $t in B) o="strong:$B";; same) o=strong:same;; *) o="$t:1316699";; esac
  [ -s rows/confirm-$t.jsonl ] || { ./truth6 "over:$KOPT@$E0" "$o" 1319221 0 300 30 4 0.002 also "$OPT" reads "by=ours&blind=0" "by=ours&blind=0.05" > rows/part-confirm-$t 2> rows/confirm-$t.err && mv rows/part-confirm-$t rows/confirm-$t.jsonl; }
done
echo done
