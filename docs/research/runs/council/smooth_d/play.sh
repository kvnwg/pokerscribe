#!/bin/bash
# play.sh SHARE/SHARES UNTIL: step 3 of README.md, B with the doubles of a smooth crowd and with those of the rows, on the same cards, blocks of 16 sessions until the hour UNTIL (seconds since 1970).
# The same line goes on after a stop. From outside: FILE (FILE?tables=DIR), SMALL and SECOND (the strangers in the same form), ROOM (the program), OUT. TRY=1: tiny blocks on cards that nobody counts.
# PRACTICE=1: the practice evening instead, on its own cards.
# There are 63 rounds, and share M plays the rounds M, M+SHARES, M+2*SHARES, ... A round is one block of each weak kind and one of each stranger: 7 blocks.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); M=${1%/*} N=${1#*/} UNTIL=${2:?}; F="${FILE:?}&read=never-all-in+near-all-in+tiny-first&map=1"; mkdir -p "$OUT"
B=$(awk -F'\t' '$1 == "trim-rise-0.02" { print $2 }' "$D/../alone/forms.txt"); [ -n "$B" ] || { echo "no form"; exit 1; }
SHAPE=$(cat "$D/shape.txt") && [[ "$SHAPE" =~ ^(large|small)$ ]] || { echo "step 2 hasn't chosen a shape (shape.txt)"; exit 1; }
KINDS=(formula amateur learned folk gut); x=16 hands=300 rounds=63 more=0
[ -z "${PRACTICE:-}" ] || more=2000
[ -z "${TRY:-}" ] || x=1 hands=30 rounds=$N
say() { echo "$(date -u +%FT%TZ) $*" >> "$OUT/steps.txt"; }
block() { # NAME CARDS KIND PEOPLE FIRST [STRANGER]
  local f=$OUT/$1-$5 cards=$2 at=()
  [ "$(date +%s)" -lt "$UNTIL" ] && [ ! -e "${W:-$OUT}/pause" ] || return 9
  [ ! -s "$f.csv" ] || return 0
  [ -z "${PRACTICE:-}" ] || cards=1321589; [ -z "${TRY:-}" ] || cards=1321619
  [ -z "${6:-}" ] || at=(--strong "$6&map=1" --weak 0)
  for again in 1 2; do
    "$ROOM" --file "$F" "${at[@]}" --table $3 --tables $4 --seed $cards --first $5 --sessions $x --hands $hands --price 60 --threads "${T:-$(nproc)}" --arms "$B,$B&doubles=$SHAPE" --out "$f.part" --moves "$f.moves" > "$f.txt" 2>&1 < /dev/null \
      && mv "$f.part" "$f.csv" && { say "$(basename "$f")"; return 0; }
  done
  say "CRASHED TWICE: $(basename "$f"): $(tail -c 200 "$f.txt" | tr '\n' ' ')"; return 1
}
wrong=0
one() { block "$@"; case $? in 9) say "its time is over"; exit $wrong;; 1) wrong=1;; esac; }
for ((r = M - 1; r < rounds; r += N)); do
  for k in 0 1 2 3 4; do
    people=1316671 first=$((210000 + more + x * r)); [ ${KINDS[$k]} != folk ] || people=1317859 first=$((190000 + more + x * r))
    one weak-${KINDS[$k]} $((1321590 + k)) ${KINDS[$k]} $people $first
  done
  [ -z "${SMALL:-}" ] || one strong-small 1321595 folk 1317859 $((190000 + more + x * r)) "$SMALL"
  [ -z "${SECOND:-}" ] || one strong-second 1321595 folk 1317859 $((195000 + more + x * r)) "$SECOND"
done
say "ended"; exit $wrong
