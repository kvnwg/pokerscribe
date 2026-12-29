#!/bin/bash
# PLAN.md, step N (4): the other tables, the plain file and the mended one on the same cards. $0, offline. What is there isn't played again.
#   FILE=big-tree-small CARDS=its-200-groups BIN=engine/target/release bash others.sh OUT      (cargo build --release -p exam -p lbr6)
O=$1; mkdir -p "$O"
P="blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in&map=1"; M=${P/near-all-in/near-all-in+${MEND:-tiny-first}}
for t in formula amateur learned; do [ -s $O/$t.json ] || { $BIN/exam play --seed 1316641 --first 300000 --table $t --arms "$P,$M" --sessions 1000 --keep 1000 --threads ${CORES:-4} > $O/$t.part && mv $O/$t.part $O/$t.json; }; date -u; done
[ -s $O/copies.json ] || { $BIN/exam play --seed 1316641 --first 300000 --table "strong:$P" --arms "$P,$M" --sessions 300 --keep 300 --threads ${CORES:-4} > $O/copies.part && mv $O/copies.part $O/copies.json; }; date -u
for g in wide-t fcpa6; do n=22000; [ $g = fcpa6 ] && n=100000; for v in plain mended; do r=never-all-in+near-all-in; [ $v = mended ] && r=$r+${MEND:-tiny-first}
  [ -s $O/$g-$v.json ] || { $BIN/lbr6 --against "blueprint:$FILE?read=$r" --tables $CARDS --load map --settings $g --deals $n --seed 1319258 --a6 off --threads ${CORES:-4} --deal-rows $O/$g-$v.csv --out $O/$g-$v.part > $O/$g-$v.log 2>&1 && mv $O/$g-$v.part $O/$g-$v.json; }; date -u; done; done
