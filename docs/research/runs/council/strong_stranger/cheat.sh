#!/bin/bash
# cheat.sh [SESSIONS]: README.md, step 3: somebody acts weak on purpose at a table with five of ours, on the real file. After every hand: how sure each of ours is that he is unlike us. $0, 4 cores.
# Ways to act: small:1 (checks and calls at most one blind, the cheapest found), gives:6 (the limper who gives up), limps:3 (limps in every third hand), and file (he doesn't act at all).
# Forms: b (B with rise=0.02) and b3 (B with the third answer in its place, all three files as guesses). Rows in $OUT (~/ss/cheat). TRY=1: practice cards.
set -uo pipefail
N=${1:-40}; WARM=${WARM:-$HOME/ss/bin/warm3}; O=${OUT:-$HOME/ss/cheat}; mkdir -p "$O"; CARDS=${CARDS:-$HOME/thinker-exam/cards}; R=never-all-in+near-all-in
FIVE="${FIVE:-$HOME/bots/five/strategy.bps}?tables=$CARDS/k200&read=$R+tiny-first&map=1"   # without its mend for very big raises, which `warm` can't take
G="stranger=${BIG:-$HOME/bots/big-tree/strategy.bps}@$CARDS/k200@$R&stranger=${SECOND:-$HOME/bots/second/strategy.bps}@$CARDS/k200-second@$R&stranger=plcp:${OUTSIDE:-$HOME/thinker-exam/B/B-small.plcp}@${OUTSIDE_CARDS:-$HOME/thinker-exam/B/buckets-200}"
B="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&pull=1:1:0.03&bluffs=off&sizes=agree"
seed=1320934; t=; [ -n "${TRY:-}" ] && { seed=1320959; t=try-; }
for way in small:1 gives:6 limps:3 file; do for form in b b3; do
  f=$O/$t$form-${way/:/-}; [ -s "$f.odds" ] && continue
  c="$B&rise=0.02"; [ $form = b3 ] && c="$B&$G"
  nice -n "${NICE:-0}" "$WARM" --file "$FIVE" --council "$c" --weak "$way" --tables 1316671 --seed $seed --sessions "$N" --hands "${HANDS:-50,150,300}" --write 0 --threads "${T:-4}" --out "$f.notes" --chips "$f.chips" --odds "$f.part" > "$f.txt" 2>&1 \
    && mv "$f.part" "$f.odds" && echo "$(date -u +%FT%TZ) $t$form $way" >> "$O/steps" || { echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps"; exit 1; }
done; done; echo "$(date -u +%FT%TZ) ${t}CHEAT WHOLE, $N sessions" >> "$O/steps"
