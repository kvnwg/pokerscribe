#!/bin/bash
# Does the small form of one of our files play exactly as the file itself? $0, one machine. See README.md.
#   OLD=FILE.bps CARDS=its card groups OTHER=another file of ours OTHER_CARDS=its card groups OUT=folder [T=4] [BEFORE=folder] [BIN=folder] [BR6=no] [N=40: council sessions a table] bash prove.sh
# Makes, checks and undoes the small file, then plays the same sessions and attackers' deals with each form and compares them.
# BEFORE: the programs as built before the small form existed. They play the ordinary file, so nothing else changed either.
# A finished step is skipped. Every line of OUT/steps.txt must end in 0. Seeds: ../../seeds.json, "small-own-file". `exam play` takes
# only the exam's own seeds: 1,316,672 is a tuning seed that has been played before for such a comparison (../outside_bot/SMALL.md).
set -uo pipefail
OLD=${OLD:?}; CARDS=${CARDS:?}; OTHER=${OTHER:?}; OTHER_CARDS=${OTHER_CARDS:?}; OUT=${OUT:?}; T=${T:-4}; BR6=${BR6:-yes}; N=${N:-40}
HERE=$(cd "$(dirname "$0")" && pwd); BIN=${BIN:-$(cd "$HERE/../../../.." && pwd)/engine/target/release}; BEFORE=${BEFORE:-$BIN}; mkdir -p "$OUT"
NEW=$OUT/small.bps; READ="read=never-all-in+near-all-in&map=1"
step() { # NAME COMMAND...: its output goes to NAME.json
  local n=$1; shift; [ -s "$OUT/$n.json" ] && return; local from=$SECONDS
  "$@" > "$OUT/$n.tmp" 2> "$OUT/$n.err"; local r=$?; mv "$OUT/$n.tmp" "$OUT/$n.json"; echo "$n: $((SECONDS - from)) s, ended with $r" | tee -a "$OUT/steps.txt"; }

step make "$BIN/blueprint" small make "$OLD" "$NEW"
step look "$BIN/blueprint" small look "$OLD"
step check "$BIN/blueprint" small check "$OLD" "$NEW"
step undo "$BIN/blueprint" small undo "$NEW" "$OUT/undone.bps"
[ -s "$OUT/sums.txt" ] || (sha256sum < "$OLD"; sha256sum < "$OUT/undone.bps"; sha256sum < "$NEW") > "$OUT/sums.txt"; rm -f "$OUT/undone.bps"
[ "$(sed -n 1p "$OUT/sums.txt")" = "$(sed -n 2p "$OUT/sums.txt")" ] && echo "undo: the same sha256" || echo "undo: ANOTHER sha256"

for f in new old; do
  if [ $f = new ]; then B=$BIN; F=$NEW; else B=$BEFORE; F=$OLD; fi
  ME="blueprint:$F?tables=$CARDS&$READ"; HIM="blueprint:$OTHER?tables=$OTHER_CARDS&$READ"
  SAFE="council:$F?tables=$CARDS&$READ&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
  play() { step "$1-$f" "$B/exam" play --seed $2 --stream $3 --table "$4" --arms "$5" --sessions $6 --first 0 --keep $6 --threads "$T"; }
  for k in formula:4 amateur:5 learned:6; do play "council-${k%:*}" 1316672 ${k#*:} ${k%:*} "$ME,$SAFE" $N; done
  play council-strong 1316672 1 "strong:$HIM" "$ME,$SAFE" $N
  play strong 1316672 2 "strong:$HIM" "$ME" 400        # the file in one seat, another file in five
  play strong-turned 1316672 3 "strong:$ME" "$HIM" 400 # and the other way round
  # one thread: with more, the threads add up their sums in any order, and the 16th digit moves from run to run
  step "fcpa6-$f" "$B/lbr6" --against "$ME" --settings fcpa6 --play "$ME" --deals 2000 --seed 1318229 --threads 1 --deal-rows "$OUT/fcpa6-$f.csv"
  step "wide-t-$f" "$B/lbr6" --against "$ME" --settings wide-t --play "$ME" --deals 100 --seed 1318230 --threads 1 --deal-rows "$OUT/wide-t-$f.csv"
  [ "$BR6" = yes ] || continue
  # BR6: the response it finds must be the same file, and win the same. It needs memory for every number of the ordinary file several times.
  step "br6-$f" "$B/blueprint" respond --strategy "$F" --tables "$CARDS" --out "$OUT/response-$f.bps" --iterations 200000 --threads 1 --seed 1318233
  step "br6-value-$f" "$B/blueprint" respond-value --strategy "$F" --tables "$CARDS" --response "$OUT/response-$f.bps" --hands 100000 --seed 1318233
done
python3 -I "$HERE/same.py" "$OUT"
