#!/bin/bash
# The trial of README.md on the lab files of lab.sh. $0, one free machine with 4 cores. A table that is there is kept, so the same command goes on after a stop.
#   L=folder of lab.sh FORKS=engine/target/release/examples/forks bash trial.sh [ROW ...]     (rows: see the end of this file)
# MINUTES=N stops each row after so long. What is there by then is read, and the page says so.
set -uo pipefail
L=${L:?}; FORKS=${FORKS:?}; T=${T:-4}; MINUTES=${MINUTES:-600}; mkdir -p "$L/trial"
at() { echo "$1?tables=$2&read=never-all-in+near-all-in"; }
B=$(at "$L/B.bps" "$L/k10"); BIG=$(at "${BIG_FILE:-none}" "${BIG_CARDS:-none}"); S=$(at "$L/S.bps" "$L/k10s")
SEARCH="search6:$B&iters=400/300/1000&min=32&leaf=$L/B.bps.leaf&map=1&multi=off"
# The fault of tools/multiway_guard.py, as the exam's own known bad version has it.
BIGPOT="search6:$B&iters=400/300/1000&min=32&work=1/1/1&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=$L/B.bps.leaf&map=1"
# The same search with a twentieth of the rounds, and on the river alone: worse bots, but quick enough to hold the forks against chips in numbers.
QUICK="search6:$B&iters=20/15/50&min=8&leaf=$L/B.bps.leaf&map=1&multi=off"
RIVER="search6:$B&iters=400/300/1000&min=32&streets=river&leaf=$L/B.bps.leaf&map=1&multi=off"
THINKER="player:think:$B&map=1"
BIG_THINKER="player:think:$BIG&map=1"
COUNCIL="council:$B&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
row() { # name, table, arms, seed, hands a number, numbers, pairs, ways
  [ -s "$L/trial/$1.done" ] && return
  echo "$(date -u +%FT%TZ) $1" | tee -a "$L/trial/steps.txt"
  timeout $((MINUTES * 60)) "$FORKS" --plain "blueprint:${P:-$B}" --arms "$3" --table "$2" --seed "$4" --hands "$5" --count "$6" --pairs "$7" --ways "${8:-all}" --threads "$T" ${EACH:+--each $EACH} ${WHOLE:+--whole-from $WHOLE} > "$L/trial/$1.jsonl" 2> "$L/trial/$1.err"
  local code=$?
  [ $code = 0 ] || [ $code = 124 ] || { echo "$(date -u +%FT%TZ) $1 FAILED" | tee -a "$L/trial/steps.txt"; return 1; }
  echo "$(date -u +%FT%TZ) $(wc -l < "$L/trial/$1.jsonl") of $6 numbers" | tee "$L/trial/$1.done" >> "$L/trial/steps.txt"
}
play() {
  case $1 in
    thinker-copies) row "$1" strong:same "$THINKER,same" 1318970 1000 1000 300 ;;
    thinker-strangers) row "$1" "strong:blueprint:$S" "$THINKER,same" 1318971 1000 1000 300 ;;
    bigpot-copies) row "$1" strong:same "$BIGPOT" 1318972 500 200 1000 ;;
    council-formula) row "$1" formula "$COUNCIL" 1318973 300 300 300 ;;
    strangers) row "$1" "strong:blueprint:$S" "$SEARCH" 1318974 20 250 1000 own,all ;;
    copies) row "$1" strong:same "$SEARCH" 1318975 20 250 1000 own,all ;;
    formula | amateur | learned) row "$1" "$1" "$SEARCH" 1318976 20 150 1000 own,all ;;
    lone) row "$1" "lone:blueprint:$S" "$SEARCH" 1318977 20 100 1000 own,all ;;
    fcpa6) row "$1" fcpa6 "$SEARCH" 1318978 20 200 100 own,all ;;
    wide-t) row "$1" wide-t "$SEARCH" 1318979 10 100 100 own,all ;;
    strangers-2) row "$1" "strong:blueprint:$S" "$SEARCH" 1318984 20 250 1000 own,all ;;
    copies-2) row "$1" strong:same "$SEARCH" 1318985 20 250 1000 own,all ;;
    formula-2 | amateur-2 | learned-2) row "$1" "${1%-2}" "$SEARCH" 1318986 20 150 1000 own,all ;;
    both-amateur | both-formula | both-learned) row "$1" "${1#both-}" "$COUNCIL,both:$COUNCIL|$SEARCH" 1318987 300 40 300 ;;
    noise-formula) WHOLE=20 row "$1" formula "$COUNCIL,both:$COUNCIL|$SEARCH" 1319530 100 60 300 own,all ;;
    noise-amateur) WHOLE=20 row "$1" amateur "$COUNCIL,both:$COUNCIL|$SEARCH" 1319531 100 60 300 own,all ;;
    noise-learned) WHOLE=20 row "$1" learned "$COUNCIL,both:$COUNCIL|$SEARCH" 1319532 100 60 300 own,all ;;
    noise-strangers) WHOLE=20 row "$1" "strong:blueprint:$S" "$COUNCIL,both:$COUNCIL|$SEARCH" 1319533 100 60 300 own,all ;;
    quick) row "$1" "strong:blueprint:$S" "$QUICK" 1318980 500 200 300 ;;
    river) row "$1" amateur "$RIVER" 1318981 2000 250 300 ;;
    sharp-strong) EACH=no row "$1" "strong:blueprint:$S" "$THINKER" 1319521 1000 12000 100 ;;
    sharp-weak) EACH=no row "$1" formula "$THINKER" 1319522 300 40000 100 ;;
    # Rule 10: the chips alone say whether the example is bad. The forks of these rows aren't worked out (one pair of play-outs is the least the program takes).
    bad-chips) EACH=no P=$BIG row "$1" "strong:blueprint:$S" "$BIG_THINKER" 1319523 1000 2000 1 dealt ;;
    bad-forks) P=$BIG row "$1" "strong:blueprint:$S" "$BIG_THINKER" 1319524 1000 1000 300 ;;
    bad-chips-2) EACH=no P=$BIG row "$1" "strong:blueprint:$S" "$BIG_THINKER&n=2" 1319525 1000 2000 1 dealt ;;
    bad-forks-2) P=$BIG row "$1" "strong:blueprint:$S" "$BIG_THINKER&n=2" 1319526 1000 1000 300 ;;
    big-formula) P=$BIG row "$1" formula "$BIG_THINKER" 1319527 300 3000 300 ;;
    big-amateur) P=$BIG row "$1" amateur "$BIG_THINKER" 1319528 300 3000 300 ;;
    big-learned) P=$BIG row "$1" learned "$BIG_THINKER" 1319529 300 3000 300 ;;
    *) echo "no row is called $1"; exit 1 ;;
  esac
}
for r in "${@:-thinker-copies thinker-strangers bigpot-copies council-formula strangers copies formula amateur learned fcpa6 lone wide-t strangers-2 copies-2 formula-2 amateur-2 learned-2 both-amateur both-formula both-learned quick river}"; do for x in $r; do play "$x" || exit 1; done; done
echo "$(date -u +%FT%TZ) trial finished" | tee -a "$L/trial/steps.txt"
