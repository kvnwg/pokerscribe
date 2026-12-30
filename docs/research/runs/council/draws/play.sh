#!/bin/bash
# play.sh MACHINE/MACHINES UNTIL: step 2 of README.md, B with the word `draws=real` and without on the same cards, blocks of 16 sessions until the hour UNTIL (seconds since 1970). The same line goes on after a stop.
# From outside: FILE (FILE?tables=DIR), SMALL and SECOND (the strangers in the same form, or empty), ROOM (the program), OUT. LAB=1: the lab's cards. TRY=1: tiny blocks on cards that nobody counts.
# Lanes: every machine plays formula, amateur and learned with five weak ones, and beside them 1: the folk, five strong (small). 2: two weak and three weak among strangers, five strong (second). 3: gut, the folk, two or three weak.
# With more than three machines the lanes begin again, on later rounds.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); M=${1%/*} N=${1#*/} UNTIL=${2:?}; F="${FILE:?}&read=never-all-in+near-all-in+tiny-first&map=1"; mkdir -p "$OUT"
B=$(awk -F'\t' '$1 == "trim-rise-0.02" { print $2 }' "$D/../alone/forms.txt"); [ -n "$B" ] || { echo "no form"; exit 1; }
base=1321465; [ -z "${LAB:-}" ] || base=1321485; x=16 hands=300; [ -z "${TRY:-}" ] || x=${TRY_SESSIONS:-1} hands=${TRY_HANDS:-30}
KINDS=(formula amateur learned gut folk); lane=$(((M - 1) % 3 + 1)) turn=$(((M - 1) / 3)) turns=$(((N + 2) / 3))
say() { echo "$(date -u +%FT%TZ) $*" >> "$OUT/steps.txt"; }
block() { # WEAK KIND(0 to 4, or the stranger's number at 0 weak) FIRST STRANGER
  local weak=$1 kind=${KINDS[$2]} first=$3 his=$4 people=1316671 cards at=() strong f
  [ "$(date +%s)" -lt "$UNTIL" ] || return 9
  case $weak in 5) cards=$((base + $2));; 0) cards=$((base + 10 + $2)) kind=folk;; *) cards=$((base + 5 + $2));; esac
  [ $kind != folk ] || people=1317859; [ -z "${TRY:-}" ] || cards=1321498
  if [ $weak != 5 ]; then [ $his = small ] && strong=${SMALL:-} || strong=${SECOND:-}; [ -n "$strong" ] || { say "without $his: weak$weak $kind $first is left out"; return 0; }; at=(--strong "$strong&map=1" --weak $weak); fi
  [ $weak = 0 ] && f=$OUT/strong-$his-$first || f=$OUT/weak$weak-$kind-$first; [ $weak != 2 ] && [ $weak != 3 ] || f=$f-$his; [ ! -s "$f.csv" ] || return 0
  for again in 1 2; do
    "$ROOM" --file "$F" "${at[@]}" --table $kind --tables $people --seed $cards --first $first --sessions $x --hands $hands --price 60 --threads "${T:-$(nproc)}" --arms "$B,$B&draws=real" --out "$f.part" --moves "$f.moves" > "$f.txt" 2>&1 < /dev/null \
      && mv "$f.part" "$f.csv" && { say "$(basename "$f")"; return 0; }
  done
  say "CRASHED TWICE: $(basename "$f"): $(tail -c 200 "$f.txt" | tr '\n' ' ')"; return 1
}
wrong=0
for ((r = turn; r < 200; r += turns)); do
  three=$((150000 + x * (3 * r + lane - 1))) one=$((150000 + x * r)); s=(small second); a=${s[$((r % 2))]} b=${s[$(((r + 1) % 2))]}
  case $lane in
    1) more=("5 4 $((150000 + x * 2 * r)) -" "0 0 $one small");;
    2) more=("2 $((r % 5)) $((150000 + x * 2 * r)) $a" "3 $(((r + 2) % 5)) $((150000 + x * 2 * r)) $b" "0 1 $one second");;
    3) more=("5 3 $one -" "5 4 $((150000 + x * (2 * r + 1))) -" "$((2 + r % 2)) $(((r + 3) % 5)) $((150000 + x * (2 * r + 1))) $a");;
  esac
  for b_ in "5 0 $three -" "5 1 $three -" "5 2 $three -" "${more[@]}"; do block $b_; case $? in 9) say "its time is over"; exit $wrong;; 1) wrong=1;; esac; done
  [ -z "${TRY:-}" ] || [ $((r + turns)) -lt "${TRY_ROUNDS:-1}" ] || break
done
say "ended"; exit $wrong
