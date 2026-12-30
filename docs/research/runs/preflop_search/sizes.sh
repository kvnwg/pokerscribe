#!/bin/bash
# Part 10 of README.md, the look: part 8's tables under the council once more (seed 1,320,010, the same hands to the last digit), with what each arm wins split by the size of the
# raise that another seat has made before the flop, in times ours. $0, offline. Nothing here is a new hand.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1320003.patch FORKS=.../forks OUT=folder [KINDS="amateur:160 learned:120 formula:60"] bash sizes.sh
# Then: python3 read_sizes.py OUT PART8/council
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); : "${OURS:?}" "${TABLES:?}" "${PATCH:?}" "${FORKS:?}" "${OUT:?}"
for k in ${KINDS:-amateur:160 learned:120 formula:60}; do
  FROM=1.6 SEED=1320010 READ=never-all-in+near-all-in+tiny-first KINDS=${k%:*} COUNT=${k#*:} MINUTES=600 PAIRS=100 WORDS="--sizes $PATCH" bash "$D/council.sh" || exit 1
done
