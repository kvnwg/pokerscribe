#!/bin/bash
# play.sh TABLE SESSIONS [UNTIL]: README.md, step 2, on the real files: the forms with a rise and those with the third answer in its place, told that they sit alone and untold. $0, 4 cores.
# TABLE: second or out (five of that stranger), two (two weak of five beside three of `second`), weak (five weak ones of a kind, 100 hands). SET: b (today's bot, B and B3, the usual) or a
# (A and A3, told). Blocks of 24 sessions, 20 at `two`, each a file of its own in $OUT
# (~/ss/play); the same line goes on where it stopped. UNTIL: seconds since 1970, no new block after it. TRY=1: practice cards, never counted.
set -uo pipefail
TABLE=${1:?}; N=${2:?}; UNTIL=${3:-9999999999}; ROOM=${ROOM:-$HOME/ss/bin/room3}; O=${OUT:-$HOME/ss/play}; mkdir -p "$O"
CARDS=${CARDS:-$HOME/thinker-exam/cards}; R=never-all-in+near-all-in
FIVE="${FIVE:-$HOME/bots/five/strategy.bps}?tables=$CARDS/k200&read=$R+tiny-first&map=1&patch=${PATCH:-$HOME/bots/five/big.patch}?from=1.6"
b=${BIG:-$HOME/bots/big-tree/strategy.bps}@$CARDS/k200@$R; s=${SECOND:-$HOME/bots/second/strategy.bps}@$CARDS/k200-second@$R; x=plcp:${OUTSIDE:-$HOME/thinker-exam/B/B-small.plcp}@${OUTSIDE_CARDS:-$HOME/thinker-exam/B/buckets-200}
as() { IFS=@ read -r f t r <<< "$1"; echo "$f?tables=$t${r:+&read=$r}&map=1"; }
case $TABLE in out) SEAT=$(as "$x"); GUESS="stranger=$b&stranger=$s";; *) SEAT=$(as "$s"); GUESS="stranger=$b&stranger=$x";; esac   # never his own file
HOME_="salt=1&home=seat"; NEW="pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&pull=1:1:0.03"; A="$NEW&bluffs=agree"; B="$NEW&bluffs=off&sizes=agree"
SET=${SET:-b}; case $SET in b) arms=("pays=0.06&credit=7.5" "$B&rise=0.02" "$B&$GUESS" "$B&rise=0.02&shared=off" "$B&$GUESS&shared=off");; a) arms=("$A&rise=0.02&shared=off" "$A&$GUESS&shared=off");; *) echo "b or a"; exit 1;; esac
n=24; [ "$TABLE" = two ] && n=20
block() { # kind:letters:people:first:cards, weak ones, hands, first session
  IFS=: read -r kind letters people from cards <<< "$1"; local first=$((from + $4)); local f=$O/$TABLE-$kind-$SET-$first; [ -n "${TRY:-}" ] && { cards=1320958; f=$O/try-$TABLE-$kind-$SET-$first; }
  [ -s "$f.csv" ] && return; [ "$(date +%s)" -ge "$UNTIL" ] && { echo "$(date -u +%FT%TZ) $TABLE: the clock" >> "$O/steps"; exit 0; }
  local words; words=$(printf "$HOME_${letters:+&kinds=$letters}&%s\n" "${arms[@]}" | paste -sd,)
  "$ROOM" --file "$FIVE" --strong "$SEAT" --weak "$2" --table "$kind" --tables "$people" --seed "$cards" --first "$first" --sessions $n --hands "$3" --price 60 --threads "${T:-4}" \
    --arms "$words" --out "$f.part" --moves "$f.moves.csv" --sure "$f.sure.csv" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" && echo "$(date -u +%FT%TZ) $(basename "$f")" >> "$O/steps" || { echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps"; exit 1; }
}
KINDS=(folk::1317859:140000:1320929 formula:TDR:1316671:160000:1320930 amateur:GTD:1316671:160000:1320931 learned:GR:1316671:160000:1320932 gut::1316671:160000:1320933)
for ((k = 0; k < N; k += n)); do
  case $TABLE in
  second) block folk::1317859:0:1320927 0 300 $k;;   # nobody weak sits there, so the kind is only a name
  out) block folk::1317859:0:1320928 0 300 $k;;
  two) for x in "${KINDS[@]}"; do block "$x" 2 300 $k; done;;
  weak) for x in "${KINDS[@]}"; do block "$(sed 's/:14\(0000:\)/:15\1/; s/:16\(0000:\)/:17\1/' <<< "$x")" 5 100 $k; done;;
  *) echo "which table?"; exit 1;; esac
done; echo "$(date -u +%FT%TZ) $TABLE $SET WHOLE, $N sessions" >> "$O/steps"
