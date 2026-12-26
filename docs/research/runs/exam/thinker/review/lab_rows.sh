#!/bin/bash
# The reviewer's rows on lab files of its own (B: 6M iterations, S: 3M). Written before any was played. A row that is there is kept.
S=/tmp/claude-0/s/572616098997/scratchpad; L=$S/lab; mkdir -p $S/out; F=$S/forks0; H=$S/forks_his
at() { echo "$1?tables=$2&read=never-all-in+near-all-in"; }
B=$(at $L/B.bps $L/k10); T=$(at $L/S.bps $L/k10s); CUT=$(at $L/cut.bps $L/k10); PUR=$(at $L/pure.bps $L/k10)
SEARCH="search6:$B&iters=400/300/1000&min=32&leaf=$L/B.bps.leaf&map=1&multi=off"
QUICK="search6:$B&iters=20/15/50&min=8&leaf=$L/B.bps.leaf&map=1&multi=off"
row() { # name program table arms seed hands numbers pairs threads more...
  local n=$1 p=$2 t=$3 a=$4 s=$5 h=$6 c=$7 k=$8 th=$9; shift 9
  [ -s $S/out/$n.done ] && return
  timeout ${LIMIT:-3000} $p --plain "blueprint:$B" --arms "$a" --table "$t" --seed $s --hands $h --count $c --pairs $k --ways ${WAYS:-all} --threads $th "$@" > $S/out/$n.jsonl 2> $S/out/$n.err; echo "$(date -u +%T) $? $(wc -l < $S/out/$n.jsonl)/$c" > $S/out/$n.done
}
for r in "$@"; do case $r in
  # bad bots that are files: the exam's own two, asked as a thinker would be
  bad-copies) row $r $F strong:same "free:blueprint:$CUT,free:blueprint:$PUR" 1319413 1000 200 100 4 ;;
  bad-strangers) row $r $F "strong:blueprint:$T" "free:blueprint:$CUT,free:blueprint:$PUR" 1319413 1000 200 100 4 ;;
  bad-formula|bad-amateur|bad-learned) row $r $F ${r#bad-} "free:blueprint:$CUT,free:blueprint:$PUR" 1319413 300 500 100 4 ;;
  bad-lone) row $r $F "lone:blueprint:$T" "free:blueprint:$CUT,free:blueprint:$PUR" 1319413 1000 100 100 4 ;;
  bad-fcpa6) row $r $H fcpa6 "free:blueprint:$CUT,free:blueprint:$PUR" 1319414 20 300 30 4 ;;
  bad-fcpa6-his) row $r $H fcpa6 "free:blueprint:$CUT,free:blueprint:$PUR" 1319414 20 300 30 4 --his "blueprint:$T" ;;
  # the attackers are slow, so only the bot that gets through the tables sits here (set at 03:22, after one row of bad-fcpa6 had shown the time)
  cut-fcpa6) row $r $H fcpa6 "free:blueprint:$CUT" 1319414 10 300 10 4 ;;
  cut-fcpa6-his) row $r $H fcpa6 "free:blueprint:$CUT" 1319414 10 300 10 4 --his "blueprint:$T" ;;
  bad-wide-t) row $r $H wide-t "free:blueprint:$CUT,free:blueprint:$PUR" 1319414 10 200 30 4 ;;
  cut-wide-t) row $r $H wide-t "free:blueprint:$CUT" 1319414 10 300 10 4 ;;
  # real search, one seat of it and five of it, copies and strangers
  quick-copies) row $r $F strong:same "$QUICK" 1319412 200 40 100 4 ;;
  quick-lone-copies) row $r $F lone:same "$QUICK" 1319412 200 40 100 4 ;;
  quick-strangers) row $r $F "strong:blueprint:$T" "$QUICK" 1319412 200 40 100 4 ;;
  quick-lone) row $r $F "lone:blueprint:$T" "$QUICK" 1319412 200 40 100 4 ;;
  quick-small-pots) row $r $F "strong:blueprint:$T" "$QUICK" 1319412 200 40 100 4 --whole-from 20 ;;
  quick-fcpa6) row $r $F fcpa6 "$QUICK" 1319415 10 100 30 4 ;;
  *) echo "no $r" ;;
esac; done
