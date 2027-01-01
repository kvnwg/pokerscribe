#!/bin/bash
# spots.sh: the forty evenings of ../LUCK.md, four at a time. FILES: the folder with the lab file and its card groups; BIN: more_price, built with look.patch on top. The same line goes on after a stop.
S=${FILES:?the folder of the lab}; OUT=${OUT:-$S/look/rows}; export BIN=${BIN:?the program}; mkdir -p "$OUT"; cd "$OUT" || exit 1
export F="$S/lab/mwi-1.bps?tables=$S/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3"
# The council of our best bot to the letter (exam/told/FROZEN_NEXT.md).
export C="=salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&shout=1&shared=off&fits=10:0.2&ahead=12:2&trust=10:0.2&deals=2&margin=0.7"
one() { IFS=: read -r t players cards n <<< "$1"; o=$t-$n; [ -e $o.csv ] || { LUCK_OUT=$o.part LUCK_EACH=25 "$BIN" "$F" $t $players $cards $n 1 300 200 0 0 $o.moves 1 "$C" 2> $o.txt; e=$?; [ $e = 0 ] && mv $o.part $o.csv; echo "$(date -u +%T) $o $e" >> steps.txt; }; }
export -f one
folk=(1317841 1317849 1317859)
for ((n = 300; n < 310; n++)); do for x in formula:1316671:1323082 amateur:1316671:1323083 learned:1316671:1323084 folk:${folk[n % 3]}:1323085; do echo "$x:$n"; done; done | xargs -P 4 -I{} bash -c 'one {}'
echo "$(date -u +%T) end" >> steps.txt
