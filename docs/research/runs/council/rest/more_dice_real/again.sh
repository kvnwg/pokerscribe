#!/bin/bash
# The folk's 64 evenings of ../MORE_DICE_REAL.md priced anew from their rows, with everybody in the mood of his evening (../more_planning/more_price.rs, `again`). Nothing is thought through again, no move changes.
#   [MACHINE=K/N] bash docs/research/runs/council/rest/more_dice_real/again.sh        this machine's share (1/1 if nothing is said), four evenings at a time; goes on where it stopped
#   bash docs/research/runs/council/rest/more_dice_real/again.sh read PACK...         the reading of the page with the folk's new prices: read.py, once all 64 are there
# First evenings of the three kinds that have no moods (all three, or one a machine if there are several): but for the time they must come out as they stand in rows.tar.xz, to the last digit, or it stops.
# It needs `five` in its small form, its mend and the cards k200, as play.sh, by sha256 (or FIVE, PATCH and CARDS from outside, unchecked). About 8 hours of a core for all: 2 hours on one machine with 4.
set -uo pipefail
cd "$(dirname "$0")" && J=$PWD && cd "$(git rev-parse --show-toplevel)" || exit 1
export W=${W:-$HOME/more-dice-again}; mkdir -p "$W/old" "$W/out"; tar -xJf "$J/rows.tar.xz" -C "$W/old" || exit 1
if [ "${1:-}" = read ]; then
  rm -rf "${W:?}/all"; mkdir "$W/all"; find "$W/old" -name '*.csv' -exec cp {} "$W/all/" \;; for x in "${@:2}"; do tar -xJf "$x" -C "$W/all" --wildcards 'folk-*.csv' || exit 1; tar -tJf "$x" | grep 'folk-'; done | sort -u | wc -l > "$W/new"
  [ "$(cat "$W/new")" = 64 ] || { echo "NOT YET: $(cat "$W/new") of the 64 evenings are priced anew"; exit 1; }
  exec python3 -I "$J/read.py" "$W/all"
fi
IFS=/ read -r M N <<< "${MACHINE:-1/1}"
place() { local what=$1 sha=$2 x; shift 2; for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done; echo "$what isn't here (sha256 $sha)" >&2; return 1; }
FIVE=${FIVE:-$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/*.bps)} || exit 1
PATCH=${PATCH-$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/*.patch)} || exit 1
CARDS=${CARDS:-$(dirname "$(place "the cards k200" 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 ~/abstraction/k200/river.abs ~/*/cards/k200/river.abs)")}; [ -f "$CARDS/river.abs" ] || exit 1
(cd engine && cargo build -q --release -p exam --example more_price) || exit 1
export BIN=${CARGO_TARGET_DIR:-$PWD/engine/target}/release/examples/more_price
# The words of play.sh, to the letter.
export FILE="$FIVE?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1${PATCH:+&patch=$PATCH?from=1.6}&kinds=GTDR&notes=on&gate=on&hedge=0.3"
export WORDS="salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1"
export PLAN="ahead=12:2&trust=10:0.2" TOLD="shared=off"
one() { IFS=: read -r table people cards number <<< "$1"; local old f=$W/out/$table-$number; [ ! -s "$f.csv" ] || exit 0; old=$(find "$W/old" -name "$table-$number.csv" | head -1)
  "$BIN" again "$old" "$FILE" "$table" "$people" "$cards" "$number" 1 300 200 1 0 "$f.part" 1 "=$WORDS&$TOLD" "=$WORDS&$PLAN&$TOLD" "=$WORDS&deals=2&$PLAN&$TOLD" "=$WORDS&margin=0.7&$PLAN&$TOLD" "=$WORDS&deals=2&margin=0.7&$PLAN&$TOLD" 2> "$f.txt" < /dev/null &&
    mv "$f.part" "$f.csv" && echo "$(date -u +%T) $table-$number" || { echo "$table-$number FAILED: $(tail -c 300 "$f.txt")"; exit 1; }; }
export -f one
kinds=(formula:1316651:1322242:7000 amateur:1316651:1322243:7000 learned:1316651:1322244:7000); [ "$N" = 1 ] || kinds=("${kinds[M % 3]}")
printf '%s\n' "${kinds[@]}" | xargs -P 4 -I{} bash -c 'one {}' || { echo "STOPPED at the three kinds"; exit 1; }
for x in "${kinds[@]}"; do t=${x%%:*}; cmp <(sed 's/,[^,]*$//' "$(find "$W/old" -name "$t-7000.csv" | head -1)") <(sed 's/,[^,]*$//' "$W/out/$t-7000.csv") || { echo "STOPPED: $t doesn't come out the same"; exit 1; }; echo "$t: the same to the last digit"; done
for r in $(seq 0 63); do [ $((r % N + 1)) != "$M" ] || echo "folk:1317853:1322245:$((7000 + r))"; done | xargs -P 4 -I{} bash -c 'one {}' || { echo "STOPPED at the folk; the same line goes on"; exit 1; }
tar -C "$W/out" -cJf "$W/again-$M-of-$N.tar.xz" $(cd "$W/out" && ls folk-*.csv) && echo "DONE: $W/again-$M-of-$N.tar.xz, $(ls "$W"/out/folk-*.csv | wc -l) evenings"
