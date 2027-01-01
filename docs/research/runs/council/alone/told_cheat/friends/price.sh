#!/bin/bash
# README.md here, "What the mend costs": evenings at weak tables on the real file, one free machine (4 cores), $0.
#   bash price.sh ROUNDS [AT_A_TIME]      rounds of five evenings of 300 hands (formula, amateur, learned, folk, gut). The same line goes on after a stop
# RULER: main with lock.patch and price.patch (the ruler knows `gut` too, and writes only rows at which the two councils differ, which is much faster); cargo build --release -p exam --example more_price.
# Behind one chair: tonight's council without its plan (it plays on in the prices), tonight's council (it moves at the table), and the same with lock=both. Each goes its own way through the hands.
set -uo pipefail
export W=${W:-$HOME/friends/price} RULER=${RULER:-$HOME/friends/more_price-differs} CARDS=${CARDS:-1323284} FIRST=${FIRST:-0}; mkdir -p "$W"
export F="$HOME/bots/five/strategy.bps?tables=$HOME/braver-exam/cards/k200&read=never-all-in+near-all-in+tiny-first&map=1&patch=$HOME/bots/five/big.patch?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3"
export C="=salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1" PLAN="&ahead=12:2&trust=10:0.2&shared=off&deals=2&margin=0.7"
one() { IFS=: read -r t people cards n <<< "$1"; o=$W/$t-$(printf %03d "$n"); [ -e "$o.csv" ] && return
  "$RULER" "$F" "$t" "$people" "$cards" "$n" 1 300 200 1+4 0 "$o.part" 1 "$C&shared=off" "$C$PLAN" "$C$PLAN&lock=both" 2> "$o.txt" && mv "$o.part" "$o.csv" || echo "$(date -u +%H:%M) $o CRASHED"; }
export -f one
folk=(1317841 1317845 1317849 1317853 1317859)
for ((r = FIRST; r < FIRST + $1; r++)); do
  for x in formula:1316671:$CARDS amateur:1316671:$((CARDS + 1)) learned:1316671:$((CARDS + 2)) folk:${folk[r % 5]}:$((CARDS + 3)) gut:1317350:$((CARDS + 4)); do echo "$x:$r"; done
done | xargs -P "${2:-4}" -I{} bash -c 'one {}'
echo "$(date -u +%H:%M) $(ls "$W"/*.csv | wc -l) evenings"
