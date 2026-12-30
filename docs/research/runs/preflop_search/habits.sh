#!/bin/bash
# Part 7's question 6 in README.md: what four easy habits win from five of our file with the big-raise patch (../exam/thinker/holes/habits.sh asks it of the plain file and of
# its reading rules). One player among five plays as the plain file, but for the habit; the forks say what he wins more than the plain file would in his seat. $0.
#   SEED=1319018 OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1319016.patch FORKS=.../forks READ=.../exam/thinker/read.py OUT=folder bash habits.sh
# TABLE: who the five are, a list of "1.6" and "1.3" (the patch's from=), each also with "+tiny-check" behind it, and "plain" or "plain+tiny-check" to check the instrument.
# FORKS is the example `forks` of the crate `exam` of claude/exam-thinker-review-1 at 7d789bb55, with search/src/patch.rs and shares.rs of this branch in it. COUNT: tables of 500 hands.
set -uo pipefail
: "${SEED:?}" "${OURS:?}" "${TABLES:?}" "${FORKS:?}" "${READ:?}"; OUT=${OUT:?}; mkdir -p "$OUT"
at() { echo "blueprint:$OURS?tables=$TABLES&read=never-all-in+near-all-in$1&map=1"; }
ARMS=${ARMS:-three=5 open=6 open=6+three=5 bet=1bb+raise=min+open=6+three=5}
NAMES=""; for a in $ARMS; do NAMES+=",free:trick:$a:$(at "")"; done
for t in ${TABLE:-1.6 1.3 1.6+tiny-check 1.3+tiny-check}; do
  [ -s "$OUT/$t.jsonl" ] && continue
  rule=; [[ $t == *+tiny-check ]] && rule=+tiny-check; from=${t%+tiny-check}
  if [ "$from" = plain ]; then five=$(at "$rule"); else five="patched:$(at "$rule")|${PATCH:?}?from=$from"; fi
  if "$FORKS" --plain "$(at "")" --arms "${NAMES#,}" --table "strong:$five" --seed "$SEED" --hands 500 --count "${COUNT:-100}" --pairs 300 --ways own,all --each no --threads "${T:-4}" > "$OUT/part" 2> "$OUT/$t.err"; then
    mv "$OUT/part" "$OUT/$t.jsonl"; rm "$OUT/$t.err"; echo "$(date -u +%FT%TZ) $t" | tee -a "$OUT/steps.txt"
  else echo "$(date -u +%FT%TZ) $t FAILED" | tee -a "$OUT/steps.txt"; exit 1; fi
  python3 "$READ" "$(echo $ARMS | tr ' ' ,)" "$OUT/$t.jsonl" > "$OUT/$t.txt"
done
