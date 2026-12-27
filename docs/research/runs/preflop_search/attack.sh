#!/bin/bash
# Question 5 of README.md (part 7's second): what LBR6 wins from the plain file and from the patched one, on the same deals. FORMS: how the patch is
# used, "cut" (only=two-far), "full", "from=1.6", "from=1.3". SETTINGS: "fcpa6 wide-t" or one of them. READ, WIDE_SEED: other reading rules of the file, other deals. FORMS=none: the plain file alone.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-tree.patch BIN=engine/target/release OUT=folder [WIDE=22000] [FCPA=20000] bash attack.sh
set -uo pipefail
OUT=${OUT:?}; BIN=${BIN:?}; T=${T:-$(nproc)}; mkdir -p "$OUT"
O="blueprint:${OURS:?}?tables=${TABLES:?}&read=${READ:-never-all-in+near-all-in}&map=1"
at() { # name, agent, setting, deals, seed
  [ -s "$OUT/$1.json" ] && return
  "$BIN/search" lbr6 --against "$2" --play "$O" --settings "$3" --deals "$4" --seed "$5" --players 6 --threads "$T" --load map --out "$OUT/$1.part" --deal-rows "$OUT/$1.csv" > "$OUT/$1.txt" 2>&1 \
    && mv "$OUT/$1.part" "$OUT/$1.json" && echo "$(date -u +%FT%TZ) $1" | tee -a "$OUT/steps.txt" || { echo "$(date -u +%FT%TZ) $1 FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
}
for s in ${SETTINGS:-fcpa6 wide-t}; do
  case $s in fcpa6) set -- fcpa6 "${FCPA:-20000}" 1319027;; wide-t) set -- wide-t "${WIDE:-22000}" "${WIDE_SEED:-1319028}";; *) echo "no setting $s"; exit 2;; esac
  at "$1-plain" "$O" "$1" "$2" "$3"
  [ "${FORMS:-}" = none ] && continue
  for f in ${FORMS:-cut full}; do at "$1-$f" "patched:$O|${PATCH:?}$(case $f in cut) echo '?only=two-far';; from=*) echo "?$f";; esac)" "$1" "$2" "$3"; done
done
echo "$(date -u +%FT%TZ) finished" >> "$OUT/steps.txt"
