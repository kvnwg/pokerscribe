#!/bin/bash
# The folk's evenings of ../MORE_DICE.md (`dice`, 38) or ../MORE_PLANNING.md (`plan`, 19) priced anew from their rows, with everybody in the mood of his evening (more_price.rs, `again`). No move changes.
#   LAB='.../mwi-1.bps?tables=.../k60' bash docs/research/runs/council/rest/more_planning/again.sh dice|plan        four at a time; goes on where it stopped; then the page's reading with the new prices
# LAB must be the very lab file that played the evenings: every machine has trained its own, and no two are the same to the byte. With another one it stops at once ("another evening than the rows'").
# First an evening of each of the three kinds, which have no moods: but for the time they must come out as before, to the last digit. In all about 200 minutes of a core for `dice` and 100 for `plan`.
set -uo pipefail
cd "$(dirname "$0")" && J=$PWD && cd "$(git rev-parse --show-toplevel)" || exit 1
case ${1:-} in dice) PACK=$J/../more_dice/rows.tar.xz;; plan) PACK=$J/rows.tar.xz;; *) echo "again.sh dice|plan"; exit 1;; esac
export WHICH=$1 FILE="${LAB:?}&read=never-all-in+near-all-in+tiny-first&map=1" W=${W:-$HOME/again-$1}; mkdir -p "$W/old" "$W/out"; tar -xJf "$PACK" -C "$W/old" || exit 1
(cd engine && cargo build -q --release -p exam --example more_price) || exit 1
export BIN=${CARGO_TARGET_DIR:-$PWD/engine/target}/release/examples/more_price
one() { IFS=: read -r table people cards number <<< "$1"; local old f=$W/out/$table-$people-$number forms=("@1" "ahead=12:2@1" "deals=2&ahead=12:2@1" "margin=0.7&ahead=12:2@1" "deals=2@1")
  [ "$WHICH" = dice ] || forms=("@1" "ahead=12:2@1" "ahead=24:2@1" "ahead=12:4@1" "ahead=24:4@1" "deals=2&ahead=12:2@1")
  [ ! -s "$f.csv" ] || exit 0; old=$(find "$W/old" -name "$table-$people-$number.csv" | head -1); [ -n "$old" ] || { echo "$1: no such evening"; exit 1; }
  "$BIN" again "$old" "$FILE" "$table" "$people" "$cards" "$number" 1 300 200 1 0 "$f.part" 1 "${forms[@]}" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.csv" && echo "$(date -u +%T) $table-$people-$number" ||
    { echo "$table-$people-$number FAILED: $(tail -c 300 "$f.txt")"; exit 1; }; }
export -f one
[ "$1" = dice ] && c=1321909 n=100 f=1321912 || { c=1321903 n=0 f=1321907; }
printf '%s\n' "formula:1316671:$c:$n" "amateur:1316671:$((c + 1)):$n" "learned:1316671:$((c + 2)):$n" | xargs -P 4 -I{} bash -c 'one {}' || { echo "STOPPED at the three kinds"; exit 1; }
for t in formula amateur learned; do cmp <(sed 's/,[^,]*$//' "$(find "$W/old" -name "$t-1316671-$n.csv" | head -1)") <(sed 's/,[^,]*$//' "$W/out/$t-1316671-$n.csv") || { echo "STOPPED: $t doesn't come out the same"; exit 1; }; echo "$t: the same to the last digit"; done
find "$W/old" -name 'folk-*.csv' | sed "s|.*/folk-\([0-9]*\)-\([0-9]*\).csv|folk:\1:$f:\2|" | sort | xargs -P 4 -I{} bash -c 'one {}' || { echo "STOPPED at the folk; the same line goes on"; exit 1; }
mkdir -p "$W/all"; find "$W/old" -name '*.csv' -exec cp {} "$W/all/" \;; cp "$W"/out/folk-*.csv "$W/all/"; echo "DONE: every evening, the folk's with their new prices, is in $W/all"
names="B,12:2,deals2,margin0.7,B-deals2"; [ "$1" = dice ] || names="B,12:2,24:2,12:4,24:4,deals2"
echo "== the folk as the page has them"; python3 -I "$J/read.py" "$names" $(find "$W/old" -name 'folk-*.csv'); echo "== the folk in the mood of their evening"; python3 -I "$J/read.py" "$names" "$W"/out/folk-*.csv
