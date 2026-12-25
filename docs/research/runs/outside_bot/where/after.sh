#!/bin/bash
# The second half of ../WHERE.md: the versions that gained most among strong files, on fresh deals, at weak tables and against fcpa6.
# After run.sh, with the same OUT and names, and BORROW_WEAK and SEARCH, the two other programs. CARDS is the first of three seeds
# (the exam's kinds, the folk, the attacker), FRESH the seed of the fresh deals. STRONG are the tables among strong files; others than
# B and ours are named in ALSO, as borrow_lead's --also takes them ("in-x" is one of x among five of the version).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); T=${T:-$(nproc)}; mkdir -p "$OUT"/{fresh,weak,fcpa6}
DEALS=${FRESH_DEALS:-2000000}; SESSIONS=${SESSIONS:-4000}; FOLK_SESSIONS=${FOLK_SESSIONS:-1000}; ATTACK=${ATTACK:-60000}
note() { echo "$(date -u +%FT%TZ) $*" >> "$OUT/steps.txt"; }
P=$(python3 -I "$HERE/read.py" pick "$OUT"); W=$(python3 -I "$HERE/read.py" weak "$OUT")
for at in ${STRONG:-other ours}; do f=$OUT/fresh/$at.jsonl; [ -s "$f" ] && continue
  "$LEAD" --ours "$OURS" --tables "$TABLES" --other "$B" ${ALSO:+--also "$ALSO"} --versions "none;all;$P" --at $at --deals "$DEALS" --seed "$FRESH" --threads "$T" > "$f.part"; mv "$f.part" "$f"; note "fresh deals, table $at"
done
for at in formula amateur learned folk; do f=$OUT/weak/$at.jsonl; [ -s "$f" ] && continue
  p=1316698 s=$CARDS n=$SESSIONS; [ $at = folk ] && p=1317851 s=$((CARDS + 1)) n=$FOLK_SESSIONS
  "$BORROW_WEAK" --ours "$OURS" --tables "$TABLES" --other "$B" --versions "$W" --at $at --players $p --seed $s --sessions "$n" --threads "$T" > "$f.part"; mv "$f.part" "$f"; note "weak table $at"
done
N="borrow:blueprint:$OURS?tables=$TABLES&read=never-all-in+near-all-in&map=1|$B&when="; i=0
IFS=';' read -ra V <<< "none;all;$P"
for v in "${V[@]}"; do f=$OUT/fcpa6/$i.csv; i=$((i + 1)); [ -s "$f" ] && continue
  "$SEARCH" lbr6 --against "$N$v" --play "${N}all" --settings fcpa6 --deals "$ATTACK" --seed $((CARDS + 2)) --players 6 --threads "$T" --out "$OUT/fcpa6/report.json" --deal-rows "$f.part" >> "$OUT/fcpa6/lines.txt"
  mv "$f.part" "$f"; note "fcpa6 against $v"
done
python3 -I "$HERE/read.py" after "$OUT" > "$OUT/reading-after.txt"
