#!/bin/bash
# one choice of ways at every table: bars.sh LABEL SEED NUMBERS ARMS TABLE...
cd /root/strong-guess; . ./arms.sh; l=$1 s=$2 n=$3 a=$4; shift 4
for t in "$@"; do
  case $t in B) o="strong:$B";; same) o=strong:same;; S) o="strong:$S";; *) o="$t:1316699";; esac
  [ -s rows/$l-$t.jsonl ] || { ./truth3 "over:$OPT@$E0" "$o" $s 0 $n 30 4 0.002 reads $a > rows/part-$l-$t 2> rows/$l-$t.err && mv rows/part-$l-$t rows/$l-$t.jsonl; }
done
