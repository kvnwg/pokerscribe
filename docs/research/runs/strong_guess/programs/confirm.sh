#!/bin/bash
# the confirming seed, question A alone: known=0.01 with 5% "any hand" against 20%, and with none for the page
cd /root/strong-guess; . ./arms.sh
for t in amateur B formula learned same; do
  case $t in B) o="strong:$B";; same) o=strong:same;; *) o="$t:1316699";; esac
  [ -s rows/confirm-$t.jsonl ] || { ./truth7 "over:$KOPT@$E0" "$o" 1319221 0 300 30 4 0.002 reads "by=ours&blind=0" "by=ours&blind=0.05" > rows/part-confirm-$t 2> rows/confirm-$t.err && mv rows/part-confirm-$t rows/confirm-$t.jsonl; }
done
echo done
