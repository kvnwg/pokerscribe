#!/bin/bash
# Part 10 of README.md, the look at what a higher `from` opens again: the four learners of a million hands who learned against the plain file, frozen, against five of our file with the
# patch from 1.6, 2 and 2.4 times ours on, each time with their biggest open (5 big blinds) as it is and just under the size from which the patch answers. The same deals for all. $0, offline.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1320003.patch LEARNERS=.../learn-plain/runs ABR6=.../abr6 OUT=folder [SEED=1320065] [DEALS=50000] bash openings.sh
# RUNS: "from:open" pairs; from 0 is the plain file, whose card tables go beside the name (learn.sh). Then: python3 read_openings.py OUT
set -uo pipefail
: "${OURS:?}" "${TABLES:?}" "${PATCH:?}" "${LEARNERS:?}" "${ABR6:?}"; OUT=${OUT:?}; mkdir -p "$OUT"
R=never-all-in+near-all-in+tiny-first; F="blueprint:$OURS?tables=$TABLES&read=$R&map=1"
for run in ${RUNS:-1.6:5 2:5 2.4:5 0:5 1.6:4.9 2:4.9 1.6:4.5 2:4.5 1.6:5.9 2.4:5.9 1.6:3.9}; do from=${run%:*}; open=${run#*:}
  for s in ${WHO:-1320011 1320012 1320013 1320014}; do n="from-$from-open-$open-$s"; [ -s "$OUT/$n.json" ] && continue
    A="patched:$F|$PATCH?from=$from"; [ "$from" = 0 ] && A="blueprint:$OURS?read=$R"; G=wide-t; [ "$open" = 5 ] || G="wide-t:open=$open"
    "$ABR6" eval --policy "$LEARNERS/plain-wide-1000000-$s/policy-1000000.json" --against "$A" --tables "$TABLES" --grid "$G" --deals "${DEALS:-50000}" --seed "${SEED:-1320065}" --threads "${T:-4}" --a6 off \
      --pick sample --deal-rows "$OUT/$n.csv" --out "$OUT/$n.part" > "$OUT/err" 2>&1 && mv "$OUT/$n.part" "$OUT/$n.json" && echo "$(date -u +%FT%TZ) $n" | tee -a "$OUT/steps.txt" || { echo "$(date -u +%FT%TZ) $n FAILED: $(tail -c 300 "$OUT/err")" | tee -a "$OUT/steps.txt"; exit 1; }
  done
done
echo "$(date -u +%FT%TZ) finished" >> "$OUT/steps.txt"
