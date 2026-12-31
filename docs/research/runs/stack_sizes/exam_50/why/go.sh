#!/bin/bash
# Two books, the ruler of single moves. BOT TABLE FIRST COUNT HANDS DEALS THREADS OUT [WAY]
# BOT: B (30 December), next (today's best, told that it sits alone), bold (next with deals=2&margin=0.7), dice (B with the old book twice, other dice: must say 0)
# WAY: old = the old book moves at the table and the new one plays on (the usual), new = the other way round. The shelf holds both books, at 50 blinds the new one speaks.
X=${BIN:-/root/why50/target/release/examples/two_books}; W=/root/exam50/w; RD='read=never-all-in+near-all-in+tiny-first&map=1'
S='kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03'
N='&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off'; A='&ahead=12:2&trust=10:0.2'
OLD="council:/root/bots/five/strategy.bps?tables=$W/cards/k200&$RD&patch=/root/bots/five/big.patch?from=1.6&"; NEW="council:shelf:$W/shelves/ours.txt?"
case $1 in
  B) K="$S&rise=0.02"; C=("$OLD$K" "$NEW$K");;
  dice) K="$S&rise=0.02"; C=("$OLD$K" "$OLD${K/salt=1/salt=2}");;
  next) K="$S$N"; C=("$OLD$K$A" "$NEW$K$A" "$NEW$K"); D=("$OLD$K$A" "$NEW$K$A" "$OLD$K");;
  bold) K="$S$N"; E='&deals=2&margin=0.7'; C=("$OLD$K$A$E" "$NEW$K$A$E" "$NEW$K$E"); D=("$OLD$K$A$E" "$NEW$K$A$E" "$OLD$K$E");;
  *) exit 2;; esac
case ${9:-old} in old) L=0; O=$((${#C[@]}-1));; new) L=1; O=0; [ -z "${D+x}" ] || { C=("${D[@]}"); O=2; };; *) exit 2;; esac
exec "$X" $2 1316672 1320800 $3 $4 $5 50 $6 $L $O "$8" $7 "${C[@]}"
