#!/bin/bash
# day.sh ROUNDS: rounds of four evenings of 300 hands, four at a time (../EACH.md). FILES: the folder with the lab file and its card groups; BIN: more_price (../more_planning/more_price.rs); OUT: where the rows go; MORE: words of further forms, one a line.
# The same line goes on after a stop.
S=${FILES:?the folder of the lab}; export BIN=${BIN:?the program}; mkdir -p "${OUT:?a folder for the rows}"; cd "$OUT" || exit 1
export F="$S/lab/mwi-1.bps?tables=$S/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3" MORE=${MORE:-}
# The council of our best bot to the letter (exam/told/FROZEN_NEXT.md).
export W="=salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&shout=1&shared=off&fits=10:0.2" P="ahead=12:2&trust=10:0.2&deals=2&margin=0.7"
one() { IFS=: read -r t players cards n <<< "$1"; o=$t-$n; [ -e $o.csv ] || { more=(); while read -r x; do [ -z "$x" ] || more+=("$W&$P&$x"); done <<< "$MORE"
  "$BIN" "$F" $t $players $cards $n 1 300 200 1+4 0 $o.part 1 "$W" "$W&$P" "$W&$P&each=0" "${more[@]}" 2> $o.txt < /dev/null; e=$?; [ $e = 0 ] && mv $o.part $o.csv; echo "$(date -u +%T) $o $e" >> steps.txt; }; }
export -f one
folk=(1317841 1317849 1317859)
for ((r = 0; r < $1; r++)); do n=$((310 + r)); for x in formula:1316671:1323086 amateur:1316671:1323087 learned:1316671:1323088 folk:${folk[r % 3]}:1323089; do echo "$x:$n"; done; done | xargs -P 4 -I{} bash -c 'one {}'
echo "$(date -u +%T) day end" >> steps.txt
