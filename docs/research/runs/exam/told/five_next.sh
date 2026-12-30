#!/bin/bash
# FIVE_NEXT.md: the told form with its lock against cheats at five weak ones, beside our best bot. One of N free machines, 4 cores, $0.
#   LOCK='upper=6:0.4' MACHINE=1/3 FILE=.../five/strategy.bps CARDS=.../k200 ROOM=.../examples/room OUT=folder bash docs/research/runs/exam/told/five_next.sh
# ROOM: `cargo build --release -p council --example room` on an engine that has the lock's words. The same line goes on where it stopped.
set -uo pipefail
[[ "${LOCK:?the words of the lock}" =~ ^[a-z]+=[0-9.:a-z]+(\&[a-z]+=[0-9.:a-z]+)*$ ]] && [[ "${MACHINE:-1/1}" =~ ^([0-9]+)/([0-9]+)$ ]] || { echo "LOCK='upper=6:0.4' MACHINE=1/3"; exit 1; }
M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]}
OUT=${OUT:?a folder}; mkdir -p "$OUT"; F="${FILE:?our file}?tables=${CARDS:?its cards}&read=never-all-in+near-all-in+tiny-first&map=1"; n=${EACH:-16} hands=${HANDS:-300}
form() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$(dirname "${BASH_SOURCE[0]}")/../../council/alone/forms.txt"; }
B=$(form trim-rise-0.02) T=$(form trim-rise-0.04-told); [ -n "$B" ] && [ -n "$T" ] || { echo "no forms"; exit 1; }
C="$T&door=0.02&$LOCK"; i=0
for block in learned:1320844:{0..8} amateur:1320845:{0..5} formula:1320846:{0..3}; do
  i=$((i + 1)); [ $((i % N)) = $((M % N)) ] || continue
  IFS=: read -r kind cards at <<< "$block"; first=$((172000 + 16 * at)); f=$OUT/$kind-$first; [ ! -s "$f.csv" ] || continue
  nice "${ROOM:?the program}" --file "$F" --table "$kind" --tables 1316671 --seed "$cards" --first $first --sessions "$n" --hands "$hands" --price 60 --threads "${T4:-4}" --arms "$B,$C,$C&plans=file" --out "$f.part" > "$f.txt" 2>&1 < /dev/null \
    && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $kind $first" >> "$OUT/steps.txt" || { echo "$(date -u +%T) FAILED $kind $first: $(tail -c 300 "$f.txt")" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%T) MACHINE $M/$N: ALL PLAYED" | tee -a "$OUT/steps.txt"
