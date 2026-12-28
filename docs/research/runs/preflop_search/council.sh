#!/bin/bash
# Question 3 of README.md, part 7, under the council: at the weak tables, what the council wins more than our file, on the plain file and on the patched one, the same tables
# and cards, by the forks (matches are too noisy: 15 bb/100 of error after 2,400 hands, 8 tables of practice). $0, offline.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1319016.patch FORKS=.../forks OUT=folder [COUNT=200] [KINDS="learned amateur formula"] bash council.sh
# FORKS: as in habits.sh, with this branch's option `patch=` of the council in it. COUNT: tables of 300 hands, from number FIRST on; MINUTES: no table of a kind is begun after so many. SEED: the cards. READ: other reading rules of the file, on both sides. WORDS: more words for the program (part 10: --sizes PATCH). Read with read.py council.
set -uo pipefail
: "${OURS:?}" "${TABLES:?}" "${PATCH:?}" "${FORKS:?}"; OUT=${OUT:?}; mkdir -p "$OUT"
F="$OURS?tables=$TABLES&read=${READ:-never-all-in+near-all-in}&map=1"; C="council:$F&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
ARMS=$C; for f in ${FROM:-1.6 1.3}; do ARMS+=",$C&patch=$PATCH?from=$f"; done
for k in ${KINDS:-learned amateur formula}; do
  [ -s "$OUT/$k.jsonl" ] && continue
  "$FORKS" --plain "blueprint:$F" --arms "$ARMS" --table "$k" --seed "${SEED:-1319024}" --hands 300 --first "${FIRST:-0}" --count "${COUNT:-200}" --pairs "${PAIRS:-300}" --ways all --each no --minutes "${MINUTES:-8}" --threads "${T:-4}" ${WORDS:-} > "$OUT/part" 2> "$OUT/err" \
    && mv "$OUT/part" "$OUT/$k.jsonl" && echo "$(date -u +%FT%TZ) $k" | tee -a "$OUT/steps.txt" || { echo "$(date -u +%FT%TZ) $k FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%FT%TZ) finished" >> "$OUT/steps.txt"
