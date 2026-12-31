#!/bin/bash
# day.sh ROUNDS: rounds of eight evenings of 300 hands, four at a time. FILES: the folder with the lab file, its search tables and `more/more_price` (../more_planning/more_price.rs).
S=${FILES:-/tmp/claude-0/s/218286063982/scratchpad}; cd "$S/dice"
export S F="$S/lab/mwi-1.bps?tables=$S/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1"
one() { IFS=: read -r t players seed n <<< "$1"; o=rows/$t-$players-$n; [ -e $o.csv ] || { $S/more/more_price "$F" $t $players $seed $n 1 300 200 1 0 $o.part 1 "@1" "ahead=12:2@1" "deals=2&ahead=12:2@1" "margin=0.7&ahead=12:2@1" "deals=2@1" 2> $o.txt; e=$?; [ $e = 0 ] && mv $o.part $o.csv; echo "$(date -u +%T) $o $e" >> rows/steps.txt; }; }
export -f one
rounds() { folk=(1317841 1317849 1317859); for r in $(seq 0 $(($1 - 1))); do
  for i in $((100+2*r)) $((101+2*r)); do for x in formula:1316671:1321909:$i amateur:1316671:1321910:$i learned:1316671:1321911:$i folk:${folk[i%3]}:1321912:$i; do echo "$x"; done; done; done; }
rounds $1 | xargs -P 4 -I{} bash -c 'one {}'
echo "$(date -u +%T) day end" >> rows/steps.txt
