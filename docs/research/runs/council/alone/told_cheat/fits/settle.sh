#!/bin/bash
# settle.sh FILL OUT: the told form beside `second` alone, on fresh cards (README.md, "The told form beside `second`, settled"). 44 rounds of 8 evenings of the costume and 15 of the one who takes all, three and one in turn; FULL, SMALL, SECOND from outside as in forms.sh. Goes on where it stopped.
set -uo pipefail
F=$(cd "$(dirname "$0")" && pwd)/forms.sh; export SEED=1321675 AT=second
for k in $(seq 0 14); do
  PASSES=$(seq -s ' ' $((3 * k)) $((3 * k + 2 < 43 ? 3 * k + 2 : 43))) WAYS=told bash "$F" "$1" "$2" && PASSES=$k WAYS=free bash "$F" "$1" "$2" || exit 1
done; echo "SETTLED: all played"
