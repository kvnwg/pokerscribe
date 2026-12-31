#!/bin/bash
# day.sh ROUNDS: rounds of four evenings of 300 hands, four at a time (../DARING.md). FILES: the folder with the lab file, its card groups and `dare/more_price` (../more_planning/more_price.rs). The same line goes on after a stop.
S=${FILES:?the folder of the lab}; cd "$S/dare" || exit 1; mkdir -p rows
export S F="$S/lab/mwi-1.bps?tables=$S/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3"
# The council of our best bot to the letter (exam/told/FROZEN_NEXT.md), its line at the told door apart.
export W="salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&shout=1&shared=off" P="ahead=12:2&trust=10:0.2" TODAY="fits=10:0.2" TIGHT="fits=10:0.1"
one() { IFS=: read -r t players seed n <<< "$1"; o=rows/$t-$n; [ -e $o.csv ] || { c="=$W&$TODAY&$P"
  ./more_price "$F" $t $players $seed $n 1 300 200 1+4 0 $o.part 1 "=$W&$TODAY" "$c&deals=2&margin=0.7" "$c&deals=2&margin=0.5" "$c&deals=2&margin=0.35" "$c&margin=0.5" "$c&margin=0.35" "=$W&$TIGHT&$P&deals=2&margin=0.7" 2> $o.txt; e=$?
  [ $e = 0 ] && mv $o.part $o.csv; echo "$(date -u +%T) $o $e" >> rows/steps.txt; }; }
export -f one
folk=(1317841 1317849 1317859)
for ((r = 0; r < $1; r++)); do n=$((200 + r)); for x in formula:1316671:1322522 amateur:1316671:1322523 learned:1316671:1322524 folk:${folk[r % 3]}:1322525; do echo "$x:$n"; done; done | xargs -P 4 -I{} bash -c 'one {}'
echo "$(date -u +%T) day end" >> rows/steps.txt
