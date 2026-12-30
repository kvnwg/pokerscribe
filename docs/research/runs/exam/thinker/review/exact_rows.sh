#!/bin/bash
# Exact checks of the third draft's "council with something under it" (their program at 3d72d2bb9): two bots that must play alike must read alike, to the last digit.
S=/tmp/claude-0/s/572616098997/scratchpad; L=$S/lab; F=$S/target3/release/examples/forks; mkdir -p $S/exact
at() { echo "$1?tables=$2&read=never-all-in+near-all-in&map=1"; }
B=$(at $L/B.bps $L/k10); T=$(at $L/S.bps $L/k10s); CUT=$(at $L/cut.bps $L/k10)
O="kinds=GTDR&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
C="council:$B&notes=on&$O"
row() { [ -s $S/exact/$1.jsonl ] && return; local n=$1 t=$2 a=$3 h=$4 c=$5; shift 5
  timeout 1500 $F --plain "blueprint:$B" --arms "$a" --table "$t" --seed 1319418 --hands $h --count $c --pairs 4 --ways own,all --threads 4 --each no "$@" > $S/exact/$n.jsonl 2> $S/exact/$n.err; echo "$(date -u +%T) $n $? $(wc -l < $S/exact/$n.jsonl)/$c"; }
# 1. the plain file itself under the council: the council, hand for hand
row file-under-amateur amateur "$C,both:$C|blueprint:$B" 100 4
row file-under-lone "lone:blueprint:$T" "$C,both:$C|blueprint:$B" 60 4 --whole-from 20
# 2. in the first hand of a session the council knows nobody and says nothing: what is under it, hand for hand. (A first try with notes=off wasn't silent: the gate keeps notes too.)
row cut-under-amateur amateur "free:blueprint:$CUT,both:$C|blueprint:$CUT" 1 1200
row cut-under-strangers "strong:blueprint:$T" "free:blueprint:$CUT,both:$C|blueprint:$CUT" 1 1200 --whole-from 20
