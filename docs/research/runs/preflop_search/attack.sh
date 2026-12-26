#!/bin/bash
# Question 5 of README.md: what LBR6 wins from the plain file and from the patched one, cut down and full, on the same deals.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-tree.patch BIN=engine/target/release OUT=folder [WIDE=22000] [FCPA=20000] bash attack.sh
set -uo pipefail
OUT=${OUT:?}; BIN=${BIN:?}; T=${T:-$(nproc)}; mkdir -p "$OUT"
O="blueprint:${OURS:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"
at() { # name, agent, setting, deals, seed
  [ -s "$OUT/$1.json" ] && return
  "$BIN/search" lbr6 --against "$2" --play "$O" --settings "$3" --deals "$4" --seed "$5" --players 6 --threads "$T" --load map --out "$OUT/$1.part" --deal-rows "$OUT/$1.csv" > "$OUT/$1.txt" 2>&1 \
    && mv "$OUT/$1.part" "$OUT/$1.json" && echo "$(date -u +%FT%TZ) $1" | tee -a "$OUT/steps.txt" || { echo "$(date -u +%FT%TZ) $1 FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
}
for s in "fcpa6 ${FCPA:-20000} 1319027" "wide-t ${WIDE:-22000} 1319028"; do set -- $s
  at "$1-plain" "$O" "$1" "$2" "$3"
  for f in ${FORMS:-cut full}; do at "$1-$f" "patched:$O|${PATCH:?}$([ $f = cut ] && echo '?only=two-far')" "$1" "$2" "$3"; done
done
echo "$(date -u +%FT%TZ) finished" >> "$OUT/steps.txt"
