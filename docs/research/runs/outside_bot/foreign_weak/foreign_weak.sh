#!/bin/bash
# ../FOREIGN_AT_WEAK_TABLES.md. WEAK and LEAD are the built examples `borrow_weak` and `borrow_lead`, OURS our file with its TABLES,
# B the outside bot's agent (plcp:FILE?tables=DIR), OUT a folder for the rows. SEED deals the exam's kinds, SEED+1 the folk, SEED+2 the
# strong tables. What is there already isn't played again.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); SEED=${SEED:-1318179}; TABLES_KIND=${TABLES_KIND:-40000}; TABLES_FOLK=${TABLES_FOLK:-4000}
DEALS=${DEALS:-1000000}; MOVES=${MOVES:-4000}; T=${T:-$(nproc)}; mkdir -p "$OUT"
# It uses SEED to SEED+8, and ours are 1,318,166 to 1,318,225 (docs/research/seeds.json).
[ "$SEED" -ge 1318166 ] && [ $((SEED + 8)) -le 1318225 ] || { echo "SEED $SEED: not all nine are ours" >&2; exit 1; }
step() { local f=$OUT/$1.jsonl; shift; [ -s "$f" ] && return; "$@" > "$f.part"; mv "$f.part" "$f"; echo "$(date -u +%FT%TZ) $(basename "$f" .jsonl)" >> "$OUT/steps.txt"; }
weak() { "$WEAK" --ours "$OURS" --tables "$TABLES" --other "$B" --threads "$T" "$@"; }
strong() { "$LEAD" --ours "$OURS" --tables "$TABLES" --other "$1" --also "b=$B" --at b --versions "none;all;foreign" --deals "$DEALS" --seed $((SEED + 2)) --threads "$T"; }
for part in tests piles; do
  versions=$(python3 -I "$HERE/foreign_weak.py" "$part")
  for at in formula amateur learned; do step "$part-$at" weak --versions "$versions" --at $at --players 1316700 --seed "$SEED" --sessions "$TABLES_KIND"; done
  step "$part-folk" weak --versions "$versions" --at folk --players 1317851 --seed $((SEED + 1)) --sessions "$TABLES_FOLK"
done
for at in formula amateur learned; do step "moves-$at" weak --moves yes --versions foreign --at $at --players 1316700 --seed "$SEED" --sessions "$MOVES"; done
step strong-sharp strong "$B"
step strong-blunt strong "$B&gaps=blunt"
python3 -I "$HERE/foreign_weak.py" read "$OUT" > "$OUT/reading.txt"
# The second and the third part, each on the next three seeds: which raises before the flop.
for part in "which blunt-opens blunt-reraises blunt" "size blunt-small blunt-large blunt-opens"; do
  read -r name one other both <<< "$part"; SEED=$((SEED + 3)); versions="none;all;all~$both;all~$one;all~$other"
  for at in formula amateur learned; do step "$name-$at" weak --versions "$versions" --at $at --players 1316700 --seed "$SEED" --sessions "$TABLES_KIND"; done
  step "$name-folk" weak --versions "$versions" --at folk --players 1317851 --seed $((SEED + 1)) --sessions "$TABLES_FOLK"
  for how in "" $both $one $other; do step "$name-strong-${how:-sharp}" strong "$B${how:+&gaps=$how}"; done
  python3 -I "$HERE/foreign_weak.py" $name "$OUT" > "$OUT/reading-$name.txt"
done
