#!/bin/bash
# split.sh SEED LABEL: which of the moves that known=0.01 forbids matter. The attacker at the outside bot's table, then the five tables.
cd /root/strong-guess; . ./arms.sh; s=$1 l=$2; BINARY=${BINARY:-./truth7}
[ -s rows/attack-$l-B.jsonl ] || { $BINARY attack "over:$KOPT@$E0" "strong:$B" $s 0 150 30 4 0.002 also "$OPT" $SPLIT > rows/part-attack-$l-B 2> rows/attack-$l-B.err && mv rows/part-attack-$l-B rows/attack-$l-B.jsonl; }
for t in formula amateur learned same B; do
  case $t in B) o="strong:$B";; same) o=strong:same;; *) o="$t:1316699";; esac
  [ -s rows/$l-$t.jsonl ] || { $BINARY "over:$KOPT@$E0" "$o" $s 0 300 30 4 0.002 also "$OPT" $SPLIT > rows/part-$l-$t 2> rows/$l-$t.err && mv rows/part-$l-$t rows/$l-$t.jsonl; }
done
echo done
