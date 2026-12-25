#!/bin/bash
# Does the small file (../SMALL.md) play exactly as the bot's own? $0, one machine.
#   DIR=the bot's folder (../README.md)  NEW=the small file  LAB="FILE.bps" CARDS=its card groups  OUT=folder  [T=4]  bash prove.sh
# Three parts: against the bot's server, matches where the server plays, and the same sessions and attackers' deals with each file.
# A finished step is skipped. Every line of OUT/steps.txt must end in 0. Seed 1,316,912 is this bot's debugging seed, 1,316,902 to 906 are its matches',
# 1,316,672 a tuning seed of the exam that the original has already played (../GAPS.md).
set -uo pipefail
DIR=${DIR:?}; NEW=${NEW:?}; LAB=${LAB:?}; CARDS=${CARDS:?}; OUT=${OUT:?}; T=${T:-4}
HERE=$(cd "$(dirname "$0")" && pwd); BIN=${BIN:-$(cd "$HERE/../../../../.." && pwd)/engine/target/release}; mkdir -p "$OUT"
OLD=$DIR/weights/B-local-2e10.plcp; G="?tables=$DIR/data/buckets-200"; AT=127.0.0.1:8391; O="$LAB?read=never-all-in+near-all-in"
L="blueprint:$LAB?tables=$CARDS&read=never-all-in+near-all-in&map=1"
step() { # NAME COMMAND...: its output goes to NAME.json
  local n=$1; shift; [ -s "$OUT/$n.json" ] && return; local from=$SECONDS
  "$@" > "$OUT/$n.tmp" 2> "$OUT/$n.err"; local r=$?; mv "$OUT/$n.tmp" "$OUT/$n.json"; echo "$n: $((SECONDS - from)) s, ended with $r" | tee -a "$OUT/steps.txt"; }

"$HERE/../serve.sh" "$DIR" 8391 > "$OUT/serve.log" 2>&1 & server=$!; trap 'kill $server 2>/dev/null' EXIT; sleep 20
for x in "menu 15000" "any 40000"; do set -- $x
  step "server-$1" "$HERE/../offline.sh" "$DIR" "$BIN/outside-reader" check $AT "$NEW$G" $1 $2 1316912 "$T"; done
match() { step "match-$1" "$HERE/../offline.sh" "$DIR" "$BIN/outside-match" --strategies "${2//BOT/plcp-check:$AT;$NEW$G}" --tables "$CARDS" --map on --deals $3 --seed $4 --threads "$T"; }
match five "BOT,$O" 16000 1316905
match one "$O,BOT" 30000 1316906
match legal "BOT,bot:random,bot:raise,bot:tag-loose,bot:mixed" 1700 1316902
match station "bot:call,BOT" 20000 1316904
kill $server; trap - EXIT

for f in new old; do
  file=$OLD; [ $f = new ] && file=$NEW; P="plcp:$file$G"
  SAFE="council:$P&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
  for k in formula:4 amateur:5 learned:6; do
    step "sessions-${k%:*}-$f" "$BIN/exam" play --seed 1316672 --stream ${k#*:} --table ${k%:*} --arms "$P" --sessions 2000 --first 0 --keep 2000 --threads "$T"
    step "council-${k%:*}-$f" "$BIN/exam" play --seed 1316672 --stream ${k#*:} --table ${k%:*} --arms "$P,$SAFE" --sessions 60 --first 0 --keep 60 --threads "$T"
  done
  step "council-strong-$f" "$BIN/exam" play --seed 1316672 --stream 1 --table "strong:$L" --arms "$P,$SAFE" --sessions 60 --first 0 --keep 60 --threads "$T"
  # one thread: with more, the threads add up their sums in any order, and the 16th digit moves from run to run
  step "fcpa6-$f" "$BIN/outside-lbr6" --against "$P" --settings fcpa6 --play "$L" --deals 1000 --seed 1316912 --threads 1 --a6 off --deal-rows "$OUT/fcpa6-$f.csv"
  step "wide-t-$f" "$BIN/outside-lbr6" --against "$P" --settings wide-t --deals 100 --seed 1316912 --threads 1 --a6 off --deal-rows "$OUT/wide-t-$f.csv"
done
python3 -I "$HERE/same.py" "$OUT"
