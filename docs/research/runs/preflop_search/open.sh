#!/bin/bash
# README.md, part 9: may the council start from the plain file under its patch where it is open? $0, offline.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1320003.patch X=engine/target/release/examples OUT=folder bash open.sh PART...
# The parts: look (the free form's worst case, quick tables), share (how often it is open, five real councils), worth (what one hand brings him, by the kind of raise), hands (U of question 2),
# safety (question 2, reads worth and hands), weak (question 1), outside (question 3, B=OUTSIDE.plcp?tables=...). LEARNERS: the policies of next.sh learners plain, with a comma between.
# A part that is there isn't played again. X: the examples then_raises and forks of the crate exam. Read with read_open.py and read.py council.
set -euo pipefail
: "${OURS:?}" "${TABLES:?}" "${PATCH:?}" "${X:?}"; OUT=${OUT:?}; T=${T:-4}; mkdir -p "$OUT"; D=$(cd "$(dirname "$0")" && pwd)
R="never-all-in+near-all-in+tiny-first"; F="$OURS?tables=$TABLES&read=$R&map=1"; P="$PATCH?from=1.6"
M="council:$F&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5&patch=$P"; W=${WORDS:-&patch-open=plain&patch-hands=8}
raises() { # name, bots, until, seed, first, sessions, more words
  [ -s "$OUT/$1.jsonl" ] && return
  "$X/then_raises" --bots "$2" --plain "$F" --spots "$F|$P" --policies "${LEARNERS:?}" --against "blueprint:$OURS?read=$R" --tables "$TABLES" --until "$3" --seed "$4" --first "$5" --sessions "$6" --threads "$T" "${@:7}" --out "$OUT/part" && mv "$OUT/part" "$OUT/$1.jsonl"
}
tables() { # name, table, seed, count
  [ -s "$OUT/$1.jsonl" ] && return
  "$X/forks" --plain "blueprint:$F" --arms "$M,$M$W" --table "$2" --seed "$3" --hands 300 --count "$4" --pairs 100 --ways all --each no --minutes 600 --threads "$T" > "$OUT/part" && mv "$OUT/part" "$OUT/$1.jsonl"
}
for part in "$@"; do case $part in
  look) raises look "patched:blueprint:$F|$P;last:$F|$P;blueprint:$F" 0 "${SEED:-1320061}" 0 "${N:-4000}";;
  share) raises share "$M&patch-open=plain" 0,10,25,50 "${SEED:-1320061}" 0 "${N:-16}";;
  worth) raises worth "patched:blueprint:$F|$P;last:$F|$P" 0 "${SEED:-1320062}" 0 "${N:-4000}" --by-spot "$OUT/worth-spots.txt";;
  hands) raises hands "$M;$M$W" 0,10,25,50 "${SEED:-1320062}" 0 "${N:-16}";;
  safety) python3 "$D/read_open.py" safety "$OUT/worth-spots.txt" "$OUT/hands.jsonl";;
  weak) for k in formula:60 learned:120 amateur:160; do tables "${k%:*}" "${k%:*}" "${SEED:-1320063}" "${N:-${k#*:}}"; done;;
  outside) S="plcp:${B:?}"; tables outside "strong:${S/plcp:plcp:/plcp:}" "${SEED:-1320064}" "${N:-60}";;
  *) echo "no part $part"; exit 2;;
esac; echo "$(date -u +%FT%TZ) $part" >> "$OUT/steps.txt"; done
