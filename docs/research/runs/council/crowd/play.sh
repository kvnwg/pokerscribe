#!/bin/bash
# One pack of the whole evenings of README.md: every table, every line, the same cards and the same people for all lines. It plays and writes rows, it says no figure.
#   FIVE=... CARDS=... PATCH=... OUT=... bash docs/research/runs/council/crowd/play.sh K/17        the counted evenings of pack K
#   SHIFT=17 ... play.sh K/17                                                                     the second look: the same tables of the crowd, the next 17 times as many evenings
#   PRACTICE=1 ... play.sh 18/17                                                                  the same from start to end on practice people and cards, never counted
#   PRACTICE=hands ... play.sh 18/17                                                              only the practice hands that every machine plays first; their check number is the last line
# The bot and its words are those of FROZEN_NEXT.md with deals=2 and margin=0.7, without the thinking. Pack K learned from ten evenings of its own a crowd (line K of tables/*.txt; 18 is for practice).
set -uo pipefail
cd "$(dirname "$0")" && J=$PWD && cd "$(git rev-parse --show-toplevel)" || exit 1
IFS=/ read -r K N <<< "${1:?K/17}"; : "${FIVE:?our file}" "${CARDS:?the folder with its cards}" "${PATCH?its mend, or nothing}" "${OUT:?where the rows go}"
EVENINGS=${EVENINGS:-12} HANDS=${HANDS:-300} THREADS=${THREADS:-4} CROWDS="formula amateur learned folk gut"
[ "$K" -ge 1 ] && [ "$K" -le 18 ] && { [ "$K" -le "$N" ] || [ -n "${PRACTICE:-}" ]; } || { echo "no pack $1"; exit 1; }
if [ -n "${PRACTICE:-}" ]; then PEOPLE=1316698 FOLK=1317858 CARD=1323431; else PEOPLE=1316746 FOLK=1317854 CARD=1323401; fi
if [ "${PRACTICE:-}" = hands ]; then EVENINGS=4 HANDS=15; fi
(cd engine && cargo build -q --release -p council --example room) || { echo "the engine didn't build"; exit 1; }
BIN=${CARGO_TARGET_DIR:-$PWD/engine/target}/release/examples/room
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; mkdir -p "$OUT"
for c in $CROWDS; do sed -n "${K}p" "$J/tables/$c.txt" > "$W/$c.txt"; [ "$(wc -w < "$W/$c.txt")" = 224 ] || { echo "no table $K of $c"; exit 1; }; done
FILE="$FIVE?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1${PATCH:+&patch=$PATCH?from=1.6}"
NOW="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&deals=2&margin=0.7&ahead=12:2&trust=10:0.2&shared=off"
i=0
for table in $CROWDS; do
  all=; others=
  for c in $CROWDS; do all+=+$W/$c.txt; [ $c = $table ] || others+=+$W/$c.txt; done
  # As it is; the right crowd's table; the library; the library without tonight's crowd; and where a book may be opened, two hundred others of the kind with open books.
  arms="$NOW,$NOW&crowd=$W/$table.txt,$NOW&crowd=${all#+},$NOW&crowd=${others#+}"; case $table in folk|gut) ;; *) arms+=",told=answers&by=mean&$NOW" ;; esac
  people=$PEOPLE; [ $table = folk ] && people=$FOLK
  from=$(date +%s)
  (cd "$W" && "$BIN" --file "$FILE" --table $table --tables $people --seed $((CARD + i)) --first $(((K - 1 + ${SHIFT:-0}) * EVENINGS)) --sessions $EVENINGS --hands $HANDS --threads $THREADS --price 60 --arms "$arms" \
    --out "$W/$table.csv" --moves "$W/$table.moves") > "$W/said.txt" 2>&1 || { echo "$table FAILED: $(tail -c 400 "$W/said.txt")"; exit 1; }
  # The lines get short names, and the folder of this machine goes out of the rows.
  for x in csv moves; do sed "s#$W/##g" "$W/$table.$x" > "$OUT/$table.$x.part" && mv "$OUT/$table.$x.part" "$OUT/$table.$x"; done
  echo "$(date -u +%T) $table: $EVENINGS evenings in $((($(date +%s) - from) / 60)) minutes"; i=$((i + 1))
done
[ "${PRACTICE:-}" != hands ] || (cd "$OUT" && for c in $CROWDS; do cat $c.csv $c.moves; done | sha256sum | cut -d ' ' -f 1)
