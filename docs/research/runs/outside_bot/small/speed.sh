#!/bin/bash
# How fast is the small file (../SMALL.md) beside the bot's own? One machine with nothing else running. Needs root (it empties the file cache).
#   DIR=the bot's folder  NEW=the small file  OUT=folder  [T=4]  bash speed.sh
# Questions one by one: from an empty cache, then again. Then programs, each from an empty cache: with all the memory, and with about 6 GB left
# (another program holds the rest). "warm" is the same program right after itself.
set -uo pipefail
DIR=${DIR:?}; NEW=${NEW:?}; OUT=${OUT:?}; T=${T:-4}; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"
BIN=${BIN:-$(cd "$HERE/../../../../.." && pwd)/engine/target/release}; G="?tables=$DIR/data/buckets-200"; LEFT=${LEFT:-6}
empty() { sync; echo 3 > /proc/sys/vm/drop_caches; }
run() { # NAME COMMAND...
  local n=$1 t; shift; t=$(date +%s.%N); "$@" > "$OUT/$n.json" 2> "$OUT/$n.err"; local r=$?
  printf '%s %.1f s, ended with %s\n' "$n" "$(echo "$(date +%s.%N) - $t" | bc)" $r | tee -a "$OUT/times.txt"; }
all() { # new|old, a word for the memory
  local P="plcp:$2$G"; local C="council:$P&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
  empty; run "questions-$1-$3" "$BIN/outside-reader" speed "$2$G" 300 1316912
  empty; run "council-$1-$3" "$BIN/exam" play --seed 1316912 --stream 4 --table formula --arms "$C" --sessions 8 --first 0 --keep 8 --threads "$T"
  run "council-$1-$3-warm" "$BIN/exam" play --seed 1316912 --stream 4 --table formula --arms "$C" --sessions 8 --first 0 --keep 8 --threads "$T"
  empty; run "plain-$1-$3" "$BIN/exam" play --seed 1316912 --stream 4 --table formula --arms "$P" --sessions 2000 --first 0 --keep 8 --threads "$T"
  run "plain-$1-$3-warm" "$BIN/exam" play --seed 1316912 --stream 4 --table formula --arms "$P" --sessions 2000 --first 0 --keep 8 --threads "$T"
  empty; run "wide-t-$1-$3" "$BIN/outside-lbr6" --against "$P" --settings wide-t --deals 40 --seed 1316912 --threads "$T" --a6 off
  run "wide-t-$1-$3-warm" "$BIN/outside-lbr6" --against "$P" --settings wide-t --deals 40 --seed 1316912 --threads "$T" --a6 off
}
all new "$NEW" all; all old "$DIR/weights/B-local-2e10.plcp" all
empty; hold=$(( $(awk '/MemAvailable/ {print $2}' /proc/meminfo) - LEFT * 1000000 ))
python3 -I -c "
import sys, time
x = bytearray(int(sys.argv[1]) * 1000)
for i in range(0, len(x), 4096): x[i] = 1
print('held', flush=True); time.sleep(1e6)" "$hold" > "$OUT/held.txt" & h=$!; trap 'kill $h 2>/dev/null' EXIT
until grep -q held "$OUT/held.txt"; do sleep 1; done; free -m | sed -n 2p >> "$OUT/held.txt"
all new "$NEW" small; all old "$DIR/weights/B-local-2e10.plcp" small
echo finished | tee -a "$OUT/times.txt"
