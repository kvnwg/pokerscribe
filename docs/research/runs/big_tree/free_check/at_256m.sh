#!/bin/bash
# AT_256M.md: today's tree (S), Route L's (M) and the bigger tree (MWI), 256 million iterations each, at the ten weaker tables and against
# five bots that always raise the pot. $0, about 75 minutes on 4 cores. Run it again after a stop: a table whose result is there is skipped.
#   bash at_256m.sh RUNS K10 OUT
# RUNS: the folder with S_1, M_1 and MWI_1 (each holds strategy-256000000.bps). K10: the card tables they were trained with. OUT: gets the results.
set -euo pipefail
P=${BIN:-$(cd "$(dirname "$0")/../../../../.." && pwd)/engine/target/release}/examples/free_check    # before any cd: $0 may be relative
[ -x "$P" ] || { echo "no program at $P: build it first"; exit 1; }
R=$(cd "$1" && pwd); K=$(cd "$2" && pwd); mkdir -p "$3"; cd "$3"
for x in S M MWI; do ln -sfn "$R/${x}_1/strategy-${AT:-256000000}.bps" "$x.bps"; [ -s "$x.bps" ] || { echo "no file for $x"; exit 1; }; done
seat() { # table, seed
  [ -s "free-$1.json" ] && return 0
  "$P" --files S=S.bps,MWI=MWI.bps,M=M.bps --tables "$K" --at "${3:-$1}" --seed "$2" --sessions "${SESSIONS:-20000}" --threads "${THREADS:-4}" > "free-$1.part"
  mv "free-$1.part" "free-$1.json"; echo "$1 done"; }
i=0; for t in mixed stations nits tags lags maniacs fish247; do seat "$t" $((1317239+i)); i=$((i+1)); done
seat formula 1316663; seat amateur 1316664; seat learned 1316665
seat raise 1317255 bots:raise
