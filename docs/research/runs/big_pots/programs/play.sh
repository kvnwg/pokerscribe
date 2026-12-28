#!/bin/bash
# The rows of ../README.md. $0, one free machine with 4 cores. From the repository's root:
#   L=folder of the files  N=rounds of a river solve in a big pot  bash docs/research/runs/big_pots/programs/play.sh ROW[:FIRST:COUNT] ...
# L holds: k200 (the 200 card groups), other.bps and other (the lab file and stranger O, by ../../search_road/programs/files.sh). BIG_FILE: our best file, small form.
# Every piece of table numbers has its own file and is played once: the same command goes on after a stop. T threads. SEED: practice instead of the row's own seed. HANDS: other hands a number.
set -uo pipefail
L=${L:?}; N=${N:?}; T=${T:-4}; BIN=${BIN:-$PWD/engine/target/release}; OUT=${OUT:-$L/rows}; mkdir -p "$OUT"
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; READ="read=never-all-in+near-all-in"
BIG="$BIG_FILE?tables=$L/k200&$READ" O="$L/other.bps?tables=$L/other&$READ"
# What isn't in a name's label changes no play: map=, cache= and mcache= only save memory.
two() { echo "search6:$1&map=1&streets=river&blind=0.2&cache=64"; }
all() { echo "$(two "$1")&multi=average&miters=6976/33984/$N&mmin=4096&mkeys=bucket&mcache=${MCACHE:-16}"; }
council() { echo "council:$1&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"; }
declare -A SEEDS=([formula]=1319331 [amateur]=1319332 [learned]=1319333 [strangers]=1319334 [c-formula]=1319335 [c-amateur]=1319336 [c-learned]=1319337 [c-strangers]=1319338
  [copies-lab]=1319327 [copies-big]=1319328 [fcpa6]=1319329 [wide-t]=1319330)
row() { # the file in the seat, the table, the seed, hands a number, pairs of play-outs, further options
  more="--ways own,all" arms= S=${SEEDS[$1]:-}
  case $1 in
    formula | amateur | learned) P=$BIG; TABLE=$1; H=20; PAIRS=1000; more="$more --players 1316700";;
    strangers) P=$BIG; TABLE="strong:blueprint:$O&map=1"; H=20; PAIRS=1000;;
    c-formula | c-amateur | c-learned) P=$BIG; TABLE=${1#c-}; H=300; PAIRS=300; more="--ways all --players 1316700"; arms=council;;
    c-strangers) P=$BIG; TABLE="strong:blueprint:$O&map=1"; H=300; PAIRS=300; more="--ways all"; arms=council;;
    copies-lab) P=$O; TABLE=strong:same; H=20; PAIRS=1000;;
    copies-big) P=$BIG; TABLE=strong:same; H=20; PAIRS=1000;;
    fcpa6) P=$O; TABLE=fcpa6; H=20; PAIRS=100;;
    wide-t) P=$O; TABLE=wide-t; H=10; PAIRS=100;;
    *) echo "no row is called $1"; exit 1;;
  esac
  if [ -n "$arms" ]; then arms="both:$(council "$P")|$(two "$P"),both:$(council "$P")|$(all "$P")"; else arms="$(two "$P"),$(all "$P")"; fi
}
for piece in "$@"; do
  IFS=: read -r name first count <<< "$piece"; row "$name"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  echo "$(date -u +%FT%TZ) $piece, N $N" >> "$OUT/steps.txt"
  "$BIN/examples/forks" --plain "blueprint:$P&map=1" --arms "$arms" --table "$TABLE" --seed "${SEED:-$S}" --hands "${HANDS:-$H}" --first "$first" --count "$count" --pairs "$PAIRS" --threads "$T" $more > "$f.new" 2> "$f.err" \
    && mv "$f.new" "$f" && rm -f "$f.err" || { echo "$(date -u +%FT%TZ) $piece FAILED: $(tail -c 300 "$f.err")" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
