#!/bin/bash
# sizes.sh SEED NUMBERS TABLE: where the holes come from that known=0.01&only=raises leaves: by our spot and by the attacker's bet size. Everything against today's search.
cd /root/strong-guess; . ./arms.sh
case $3 in B) o="strong:$B";; same) o=strong:same;; *) o="$3:1316699";; esac
[ -s rows/sizes-$3.jsonl ] || { ./truth10 sizes "over:$KOPT&only=raises@$E0" "$o" $1 0 $2 30 4 0.002 also "$OPT" "$KOPT" $SPOTS > rows/part-sizes-$3 2> rows/sizes-$3.err && mv rows/part-sizes-$3 rows/sizes-$3.jsonl; }
