#!/bin/bash
# FIVE_NEXT.md: the told form with its lock against cheats at five weak ones, beside our best bot. One of N free machines, 4 cores, $0.
#   LOCK='upper=6:0.3' BRANCH=claude/my-own MACHINE=1/2 FILE=.../five/strategy.bps CARDS=.../k200 ROOM=.../examples/room OUT=folder bash docs/research/runs/exam/told/five_next.sh
# ROOM: `cargo build --release -p council --example room` on an engine that has the lock's words. The same line goes on where it stopped.
set -uo pipefail
[[ "${LOCK:?the words of the lock}" =~ ^[a-z]+=[0-9.:a-z]+(\&[a-z]+=[0-9.:a-z]+)*$ ]] && [[ "${MACHINE:-1/1}" =~ ^([0-9]+)/([0-9]+)$ ]] || { echo "LOCK='upper=6:0.4' MACHINE=1/2"; exit 1; }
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
# BRANCH=claude/my-own: the rows go there unread, as one commit on top of what the branch holds; nothing is checked out.
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || exit 0
cd "$(dirname "${BASH_SOURCE[0]}")" && cd "$(git rev-parse --show-toplevel)" || exit 1
at=docs/research/runs/exam/told/five_next_rows/machine-$M-of-$N.tar.xz; pack=$(mktemp) index=$(mktemp -u); tar -C "$OUT" --exclude='*.part' -cJf "$pack" . || exit 1
for wait in 2 4 8 16 60 60 0; do
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" && on=$(git rev-parse FETCH_HEAD) && GIT_INDEX_FILE=$index git read-tree "$on" && blob=$(git hash-object -w "$pack") \
    && GIT_INDEX_FILE=$index git update-index --add --cacheinfo "100644,$blob,$at" && tree=$(GIT_INDEX_FILE=$index git write-tree) \
    && new=$(git commit-tree "$tree" -p "$on" -m "FIVE NEXT, MACHINE $M OF $N: ALL ITS ROWS ARE THERE, unread") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" && { echo "$(date -u +%T) DONE AND PUSHED"; exit 0; }
  sleep $wait
done
echo "$(date -u +%T) NOT PUSHED: the rows are in $OUT, the same line again"; exit 1
