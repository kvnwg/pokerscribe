#!/bin/bash
# chips.sh TABLE FROM TO: README.md, "Then the chips": what the picked files win and lose at the table, on the real files. $0, 4 cores. Sessions FROM to TO less one, in blocks of 24 (20 at `two`).
# TABLE: second, out or small (five of that examiner, 300 hands) or two (two weak of five beside three of `second`, the five kinds). GUESSES: the words that carry.py printed.
# Each block is a file of its own in $OUT (~/ss/chips); the same line goes on where it stopped. TRY=1: practice cards, never counted. The other settings: track.sh.
set -uo pipefail
TABLE=${1:?}; FROM=${2:?}; TO=${3:?}; ROOM=${ROOM:?the program}; O=${OUT:-$HOME/ss/chips}; mkdir -p "$O"; C=${CARDS:-$HOME/thinker-exam/cards}; R=never-all-in+near-all-in
FIVE="${FIVE:-$HOME/bots/five/strategy.bps}?tables=$C/k200&read=$R+tiny-first&map=1&patch=${PATCH:-$HOME/bots/five/big.patch}?from=1.6"
second="${SECOND:-$HOME/bots/second/strategy.bps}?tables=$C/k200-second&read=$R&map=1"
case $TABLE in
  second|two) SEAT=$second;; small) SEAT="${SMALL:-$HOME/bots/small/strategy.bps}?tables=$C/k10&read=$R&map=1";;
  out) SEAT="plcp:${OUTSIDE:-$HOME/thinker-exam/B/B-small.plcp}?tables=${OUTSIDE_CARDS:-$HOME/thinker-exam/B/buckets-200}&map=1";; *) echo "which table?"; exit 1;; esac
B="pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&pull=1:1:0.03&bluffs=off&sizes=agree"; G=${GUESSES:?what carry.py printed}
# Today's bot; B untold with its rise; with the files in its place, untold and told; told with the files and the rise together; told with the steeper rise and no files, which is what goes on if no files do.
arms=("pays=0.06&credit=7.5" "$B&rise=0.02" "$B&$G" "$B&$G&shared=off" "$B&rise=0.02&$G&shared=off" "$B&rise=0.04&shared=off")
n=24; [ "$TABLE" = two ] && n=20
block() { # kind, letters, people, first session, cards, weak ones, session
  local f=$O/$TABLE-$1-$7 cards=$5; [ -n "${TRY:-}" ] && { cards=1321140; f=$O/try-$TABLE-$1-$7; }; [ -s "$f.csv" ] && return
  local words; words=$(printf "salt=1&home=seat${2:+&kinds=$2}&%s\n" "${arms[@]}" | paste -sd,)
  "$ROOM" --file "$FIVE" --strong "$SEAT" --weak "$6" --table "$1" --tables "$3" --seed "$cards" --first $(($4 + $7)) --sessions $((TO - $7 < n ? TO - $7 : n)) --hands "${HANDS:-300}" --price 60 --threads "${T:-4}" \
    --arms "$words" --out "$f.part" --moves "$f.moves.csv" --sure "$f.sure.csv" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" && echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$O/steps" || { echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps"; exit 1; }
}
for ((k = FROM; k < TO; k += n)); do case $TABLE in
  second) block folk "" 1317859 0 1321109 0 $k;;     # nobody weak sits there, so the kind is only a name
  out) block folk "" 1317859 0 1321110 0 $k;;
  small) block folk "" 1317859 0 1321111 0 $k;;
  two) block folk "" 1317859 190000 1321112 2 $k; block formula TDR 1316671 210000 1321113 2 $k; block amateur GTD 1316671 210000 1321114 2 $k; block learned GR 1316671 210000 1321115 2 $k; block gut "" 1316671 210000 1321116 2 $k;;
esac; done
