#!/bin/bash
# attack.sh rivers SEED NUMBERS TABLE   what an attacker who knows our play wins on every river, worked out exactly: search with known=0.01 and less "any hand"
# attack.sh lbr6 SEED DEALS OPTIONS     what fcpa6 wins from a searcher with these options on the lab file
cd /root/strong-guess; . ./arms.sh
case $1 in
  rivers) case $4 in B) o="strong:$B";; same) o=strong:same;; *) o="$4:1316699";; esac
    [ -s rows/attack-$4.jsonl ] || { ./truth6 attack "over:$KOPT@$E0" "$o" $2 0 $3 30 4 0.002 also "$OPT" reads $ATTACKED > rows/part-attack-$4 2> rows/attack-$4.err && mv rows/part-attack-$4 rows/attack-$4.jsonl; };;
  lbr6) f=rows/lbr6-$(echo "$4" | tr '&=/+' '____'); [ -s $f.csv ] || { ./search-bin lbr6 --against "${4:+over:$4@}$E0" --settings fcpa6 --play "$E0" --load map --deals $3 --seed $2 --threads 4 --a6 off --deal-rows $f.part --out $f.json > /dev/null 2> $f.err && mv $f.part $f.csv; };;
esac
