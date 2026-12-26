#!/bin/bash
# The judge of README.md, part 5, on a machine that has the outside bot's file: the patch against the plain file, five of the outside bot at the
# table and one of it, priced at the forks. First cards 1,319,029, again on 1,319,030; the cut patch (part 6) 1,319,013 and 1,319,014 (SEED=1319013).
#   OURS=.../strategy.bps TABLES=.../k200 B=OUTSIDE.plcp?tables=... PATCH=.../big-tree.patch X=engine/target/release/examples OUT=folder bash judge.sh
# PATCH may name several, with a space between: each sits at the same tables. A table that is there is kept, so the same command goes on after a stop. PARTS="five lone" for the first cards only. READ: other reading rules of the file.
set -uo pipefail
OUT=${OUT:?}; X=${X:?}; T=${T:-$(nproc)}; mkdir -p "$OUT"
O="blueprint:${OURS:?}?tables=${TABLES:?}&read=${READ:-never-all-in+near-all-in}&map=1"
S="plcp:${B:?}"; S=${S/plcp:plcp:/plcp:}
ARMS=; for p in ${PATCH:?}; do ARMS+="${ARMS:+;}patched:$O|$p"; done; A=${SEED:-1319029}
at() { # name, table, seed
  [ -s "$OUT/$1.jsonl" ] && return
  if "$X/preflop_forks" --plain "$O" --arms "$ARMS" --table "$2" --seed "$3" --count "${N:-300}" --hands 1000 --threads "$T" > "$OUT/$1.part" 2> "$OUT/$1.err"; then
    mv "$OUT/$1.part" "$OUT/$1.jsonl"; rm "$OUT/$1.err"; echo "$(date -u +%FT%TZ) $1" | tee -a "$OUT/steps.txt"
  else echo "$(date -u +%FT%TZ) $1 FAILED" | tee -a "$OUT/steps.txt"; exit 1; fi
}
for part in ${PARTS:-five lone five2 lone2}; do
  case $part in five) at five "strong:$S" $A;; lone) at lone "lone:$S" $A;; five2) at five2 "strong:$S" $((A + 1));; lone2) at lone2 "lone:$S" $((A + 1));; *) echo "no part $part"; exit 2;; esac
done
echo "$(date -u +%FT%TZ) finished" >> "$OUT/steps.txt"
