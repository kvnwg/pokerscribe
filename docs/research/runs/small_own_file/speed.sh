#!/bin/bash
# How fast is the small form beside the file itself? One machine with nothing else running. Needs root (it empties the file cache). See README.md.
#   OLD=FILE.bps NEW=its small form CARDS=its card groups OUT=folder [T=4] [LEFT=6] [WHAT="all small"] bash speed.sh
# Programs, each from an empty file cache, then again right after itself ("warm"): with all the memory, and with about LEFT GB free (another
# program holds the rest).
set -uo pipefail
OLD=${OLD:?}; NEW=${NEW:?}; CARDS=${CARDS:?}; OUT=${OUT:?}; T=${T:-4}; LEFT=${LEFT:-6}; WHAT=${WHAT:-all small}
HERE=$(cd "$(dirname "$0")" && pwd); BIN=${BIN:-$(cd "$HERE/../../../.." && pwd)/engine/target/release}; mkdir -p "$OUT"
READ="read=never-all-in+near-all-in&map=1"
empty() { sync; echo 3 > /proc/sys/vm/drop_caches; }
run() { # NAME COMMAND...
  local n=$1 t; shift; t=$(date +%s.%N); "$@" > "$OUT/$n.json" 2> "$OUT/$n.err"; local r=$?
  printf '%s %.1f s, ended with %s\n' "$n" "$(echo "$(date +%s.%N) - $t" | bc)" $r | tee -a "$OUT/times.txt"; }
twice() { local n=$1; shift; empty; run "$n" "$@"; run "$n-warm" "$@"; }
all() { # new|old FILE, a word for the memory
  local P="blueprint:$2?tables=$CARDS&$READ"
  local C="council:$2?tables=$CARDS&$READ&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
  play() { twice "$1" "$BIN/exam" play --seed 1318231 --stream 4 --table formula --arms "$2" --sessions $3 --first 0 --keep 0 --threads "$T"; }
  play "council-$1-$3" "$C" 12
  play "plain-$1-$3" "$P" 2000
  twice "wide-t-$1-$3" "$BIN/lbr6" --against "$P" --settings wide-t --play "$P" --deals 60 --seed 1318231 --threads "$T"
}
case " $WHAT " in *" all "*) all new "$NEW" all; all old "$OLD" all;; esac
case " $WHAT " in *" small "*)
  empty; hold=$(( $(awk '/MemAvailable/ {print $2}' /proc/meminfo) - LEFT * 1000000 ))
  python3 -I -c "
import sys, time
x = bytearray(int(sys.argv[1]) * 1000)
for i in range(0, len(x), 4096): x[i] = 1
print('held', flush=True); time.sleep(1e6)" "$hold" > "$OUT/held.txt" & h=$!; trap 'kill $h 2>/dev/null' EXIT
  until grep -q held "$OUT/held.txt"; do sleep 1; done; free -m | sed -n 2p >> "$OUT/held.txt"
  all new "$NEW" small; all old "$OLD" small;; esac
echo finished | tee -a "$OUT/times.txt"
