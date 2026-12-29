#!/bin/bash
# The strikes of README.md, step 1: a list of jobs, one session of notes each, four at a time (a session is one thread's work). The same command goes on after a stop.
#   FILE=... TABLES=... OUT=... BIN=... bash strikes.sh search|more|prices
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); export T=1; [ -d "${OUT:?}" ]
jobs() { # NOTES WAY ATTACKERS SEED DEALS SESSIONS [FROM]
  for ((k = ${7:-0}; k < $6; k++)); do echo "$k strike:$1:$2:$3:$4:$5:1"; done; }
files() { for ((k = 0; k < $4; k++)); do echo "$k plainfile:$1:$2:$3:1"; done; }
run() { xargs -P 4 -L 1 bash -c 'FIRST=$0 bash "'"$D"'/run.sh" "$1"' >> "$OUT/strikes.out" 2>&1; }
ALL=trap6+fcpa6+fc6+trap-turn+trap-half+trap-river+half6+trap-all
case "${1:?}" in
search) { files $ALL 1320362 100 8; jobs small1 agreed $ALL 1320362 100 8; } | run
  { files wide-t 1320362 50 8; jobs small1 agreed wide-t 1320362 50 8; } | run;;
more) for n in gives6 limps1 stays stabs6; do jobs $n agreed "${BEST:?the attackers, joined by +}" 1320362 100 8; done | run;;
prices) { files "${BEST:?}" 1320363 300 16; for w in today agreed; do for n in small1 gives6; do jobs $n $w "$([ $n = small1 ] && echo "$BEST" || echo "${BEST/+fcpa6/}")" 1320363 300 16; done; done; } | run
  { files "$BEST" 1320363 200 8; for w in average plain; do for n in small1 gives6; do jobs $n $w "$([ $n = small1 ] && echo "$BEST" || echo "${BEST/+fcpa6/}")" 1320363 200 8; done; done; } | run;;
esac
echo "$(date -u +%FT%TZ) $1 ended" >> "$OUT/steps.txt"
