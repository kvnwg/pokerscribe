#!/bin/bash
# play.sh WEAK UNTIL: the roof of README.md, whole rounds of all five kinds until the hour UNTIL (seconds since 1970) or until ROUNDS are there. The same command goes on after a stop.
# WEAK: 5 (all five weak) or 3 (three weak ones beside two copies of the stranger). FIVE, MEND, STRANGER, CARDS (k200), CARDS2 (the stranger's), ROOM: the files and the program. OUT (~/company) gets rows/.
# PRACTICE=1: practice cards, never counted.
set -uo pipefail
N=${1:?}; UNTIL=${2:?}; O=${OUT:-$HOME/company}; mkdir -p "$O/rows"
D=$(cd "$(dirname "$0")" && pwd); B=$(awk -F'\t' '$1 == "trim-rise-0.02" { print $2 }' "$D/../alone/forms.txt"); [ -n "$B" ] || exit 1
R="read=never-all-in+near-all-in+tiny-first&map=1"; F="$FIVE?tables=$CARDS&$R&patch=$MEND"
BESIDE=(); [ "$N" = 3 ] && BESIDE=(--weak 3 --strong "$STRANGER?tables=$CARDS2&read=never-all-in+near-all-in&map=1")
ARMS="$B,$B&gate=off,$B&gate=off&shared=off"; n=${EACH:-4}; P=410000; [ -n "${PRACTICE:-}" ] && P=400000      # other people in practice
for r in $(seq 0 $((${ROUNDS:-999} - 1))); do for t in formula amateur learned gut folk; do
  f=$O/rows/w$N-$t-$(printf %02d "$r"); [ -s "$f.csv" ] && continue; [ "$(date +%s)" -ge "$UNTIL" ] && break 2
  case $t in formula) S=1;; amateur) S=2;; learned) S=3;; gut) S=4;; folk) S=5;; esac
  W=1316671; [ $t = folk ] && W=1317849
  S=$((1321500 + S + (N == 3 ? 5 : 0))); [ -n "${PRACTICE:-}" ] && S=$((S + 30))
  if "$ROOM" --file "$F" "${BESIDE[@]}" --arms "$ARMS" --table $t --tables $W --seed $S --first $((P + n * r)) --sessions "$n" --hands 300 --price 60 --threads 4 --moves "$f.moves" --track "$f.track" --every 1 --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) w$N $t $r" >> "$O/steps.txt"; else echo "$(date -u +%T) w$N $t $r FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps.txt"; exit 1; fi
done; done
echo "$(date -u +%T) w$N ended" >> "$O/steps.txt"
