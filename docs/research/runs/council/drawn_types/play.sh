#!/bin/bash
# play.sh SHARE/SHARES UNTIL: step 3 of README.md, our best bot's council with the drawn types and with the learned ones, on the same cards, blocks of 16 sessions until the hour UNTIL (seconds since 1970).
# The same line goes on after a stop. From outside: FILE (FILE?tables=DIR), MEND (the file's own mend), SMALL and SECOND (the strangers in the same form), ROOM (the program), OUT. TRY=1: tiny blocks on cards that nobody counts.
# PRACTICE=1: the practice evening instead, on its own cards.
# There are 63 rounds, and share M plays the rounds M, M+SHARES, M+2*SHARES, ... (BACK=1: the last one first). A round is one block of each weak kind and one of each stranger: 7 blocks.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); M=${1%/*} N=${1#*/} UNTIL=${2:?}; F="${FILE:?}&read=never-all-in+near-all-in+tiny-first&map=1&patch=${MEND:?}?from=1.6"; mkdir -p "$OUT"
# The council of our best bot of 31 December 2026 (../../exam/told/FROZEN_NEXT.md) without its planning, ahead= and trust=, which takes five times as long.
B="notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off"
KINDS=(formula amateur learned folk gut); x=16 hands=300 rounds=63 more=0
[ -z "${PRACTICE:-}" ] || more=-5000
[ -z "${TRY:-}" ] || x=1 hands=30 rounds=$N
say() { echo "$(date -u +%FT%TZ) $*" >> "$OUT/steps.txt"; }
block() { # NAME CARDS KIND PEOPLE FIRST [STRANGER]
  local f=$OUT/$1-$5 cards=$2 at=()
  [ "$(date +%s)" -lt "$UNTIL" ] && [ ! -e "${W:-$OUT}/pause" ] || return 9
  [ ! -s "$f.csv" ] || return 0
  [ -z "${PRACTICE:-}" ] || cards=1322105; [ -z "${TRY:-}" ] || cards=1322119
  [ -z "${6:-}" ] || at=(--strong "$6&map=1" --weak 0)
  for again in 1 2; do
    "$ROOM" --file "$F" "${at[@]}" --table $3 --tables $4 --seed $cards --first $5 --sessions $x --hands $hands --price 60 --threads "${T:-$(nproc)}" --arms "$B,$B&types=drawn" --out "$f.part" --moves "$f.moves" > "$f.txt" 2>&1 < /dev/null \
      && mv "$f.part" "$f.csv" && { say "$(basename "$f")"; return 0; }
  done
  say "CRASHED TWICE: $(basename "$f"): $(tail -c 200 "$f.txt" | tr '\n' ' ')"; return 1
}
wrong=0
one() { block "$@"; case $? in 9) say "its time is over"; exit $wrong;; 1) wrong=1;; esac; }
mine=(); for ((r = M - 1; r < rounds; r += N)); do mine+=($r); done; [ -z "${BACK:-}" ] || mine=($(printf '%s\n' "${mine[@]}" | tac))
for r in "${mine[@]}"; do
  for k in 0 1 2 3 4; do
    people=1316671 first=$((310000 + more + x * r)); [ ${KINDS[$k]} != folk ] || people=1317859
    one weak-${KINDS[$k]} $((1322106 + k)) ${KINDS[$k]} $people $first
  done
  [ -z "${SMALL:-}" ] || one strong-small 1322111 folk 1317859 $((315000 + more + x * r)) "$SMALL"
  [ -z "${SECOND:-}" ] || one strong-second 1322111 folk 1317859 $((325000 + more + x * r)) "$SECOND"
done
say "ended"; exit $wrong
