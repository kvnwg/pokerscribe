#!/bin/bash
# All counts of README.md without the thinking, in the order of the files. Each row waits for its files; the same command goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder bash count.sh [50] [200] [100] [75] [150] [mix] [long] [shallow]
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); export L=${L:?} BIN=${BIN:?} OUT=${OUT:?}; . "$D/names.sh"
wait_for() { for f in "$@"; do until [ -s "$L/$f.bps" ]; do sleep 20; done; done; }
rows() { # name, stacks, stream, strangers (or no: weak tables only), arms...
  local n=$1 s=$2 c=$3 five=$4; shift 4
  [ "$five" = no ] || bash "$D/play.sh" "strong-$n" 6000 12 "$five" "$s" "$c" "$@"
  for k in formula amateur learned; do bash "$D/play.sh" "$k-$n" 2400 12 $k "$s" "$c" "$@"; done
  echo "$(date -u +%FT%TZ) counted $n" | tee -a "$OUT/steps.txt"
}
pre() { echo "pre=borrow:$(plain "$1")|$(plain "$2")&when=pre"; }
for n in ${*:-50 200 100 mix}; do case $n in
  50)  wait_for s50 o50 o100;   rows 50 50 1320752 strong:s50 o50 o100 "$(pre o100 o50)";;
  200) wait_for s200 o200 o100; rows 200 200 1320753 strong:s200 o200 o100 "$(pre o100 o200)";;
  100) wait_for s100 o100 o100b; rows 100 100 1320751 strong:s100 o100 o100b;;
  75)  wait_for s75 o75 o50 o100; rows 75 75 1320768 strong:s75 o75 o100 o50;;
  150) wait_for s150 o150 o100 o200; rows 150 150 1320769 strong:s150 o150 o100 o200;;
  long) wait_for s200 o200long o200 o100; rows long 200 1320753 strong:s200 o200long o200 o100;;      # on the deals of 200
  shallow) wait_for o50 o75 o100; rows shallow 100 1321421 no o50 o75 o100;;                         # a shallower book for weak tables?
  shallow-strong) wait_for s100 o50 o75 o100; bash "$D/play.sh" strong-shallow 6000 12 strong:s100 100 1321427 o50 o75 o100;;
  mix) wait_for s50 s100 s200 o50 o100 o200
       rows mix drawn:20,35,50,70,85,95,100,100,100,105,115,130,160,200,250 1320754 "strong=$(depth s)" "near=$(depth o)" o100;;
esac; done
