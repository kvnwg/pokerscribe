#!/bin/bash
# "Safety" of README.md: does somebody who fools the notes get more out of D when D also gets the council's guess? The instrument and the notes of ../one_bot/FOOLED.md (fooled.sh),
# fresh cards, one bot more. Only after the every-street rows said yes. $0, 4 cores, 6 GB of memory. The same command goes on after a stop and plays nothing twice:
#   BIN=.../examples bash docs/research/runs/council_guess/safe.sh      from the repository's root; FROM, TO: a share of the 40 sets of notes, for two machines
# BIN: the examples folder of the engine that played every.sh, with forks and warm. PRACTICE=1: two sets of notes on practice cards, never counted.
# HOW=posterior@river: the guess on the last card only, if that is what every.sh left standing.
set -uo pipefail
HERE=$PWD/docs/research/runs/council_guess; SLOTS=$PWD/docs/research/runs/one_bot/fooled_slots.txt; L=${L:-$HOME/council-guess-files}; T=${T:-4}; BIN=${BIN:?the examples folder of the engine}
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; K=${K:-}; for k in "$HOME"/*/k200 "$HOME"/*/cards/k200 "$L/k200"; do [ -z "$K" ] && [ -s "$k/flop.abs" ] && K=$k; done
[ -s "$K/flop.abs" ] || { echo "the 200 card groups: K="; exit 1; }
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE isn't the bot's file: ask the manager"; exit 1; }
FROM=${FROM:-0} TO=${TO:-40} COUNT=6 TRAP=1319894 FCPA=1319895; HOW=${HOW:-posterior}; OUT=safe; [ "$HOW" = posterior ] || OUT=safe-${HOW#*@}; W=$L/$OUT
[ -z "${PRACTICE:-}" ] || { W=$L/$OUT-practice TRAP=1319896 FCPA=1319896 TO=$((FROM + 2)) COUNT=2; }
mkdir -p "$W/rows"; NOTES=$L/notes.txt; export RAYON_NUM_THREADS=1
FILE="$BIG_FILE?tables=$K&read=never-all-in+near-all-in+tiny-first&map=1" WORDS="salt=1&home=seat&pays=0.06&credit=7.5"
D="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@blueprint:$FILE"
[ -s "$NOTES" ] || { "$BIN/warm" --file "$FILE" --council "$WORDS" --weak small:1 --tables 1316627 --seed 1319487 --sessions 40 --hands 5,10,20,40 --write 40 --odds "$L/odds.txt" --threads "$T" \
  --out "$NOTES.part" > "$L/warm.txt" && mv "$NOTES.part" "$NOTES"; } || exit 1
[ "$(sha256sum "$NOTES" | cut -c1-8)" = 367e56dd ] || { echo "other notes than in FOOLED.md"; exit 1; }
play() {
  read -r who slot session hands <<< "$1"; f=$W/rows/$who-$slot.jsonl; [ -s "$f" ] && return
  open="open:$NOTES@$session@$hands" seed=$TRAP; [ "$who" = trap6 ] || seed=$FCPA
  # In this order, and safe.py knows it: D with shut notes; fooled: D, D with the council's guess, the council alone.
  "$BIN/forks" --plain "blueprint:$FILE" --arms "$D,$open:both:council:$FILE&$WORDS|$D,$open:both:hands=$HOW:council:$FILE&$WORDS|$D,$open:council:$FILE&$WORDS" --table "$who" --seed "$seed" \
    --hands 25 --first $((12 * slot)) --count "$COUNT" --pairs 300 --ways all --threads 1 > "$f.part" 2>> "$W/err.txt" && mv "$f.part" "$f" && echo "$(date -u +%FT%TZ) $who $slot" >> "$W/steps.txt" ||
    { echo "$(date -u +%FT%TZ) FAILED: $who $slot" >> "$W/steps.txt"; return 255; }
}
export -f play; export BIN FILE WORDS D HOW NOTES TRAP FCPA COUNT W
echo "$(date -u +%FT%TZ) start, sets $FROM to $TO, engine $(git rev-parse --short HEAD)" >> "$W/steps.txt"
head -"$TO" "$SLOTS" | tail -n +$((FROM + 1)) | while read -r slot session hands; do echo "trap6 $slot $session $hands"; echo "fcpa6 $slot $session $hands"; done |
  xargs -d '\n' -P "$T" -I{} bash -c 'play "{}"' || { tail -3 "$W/steps.txt" "$W/err.txt"; echo "SAFE FAILED"; exit 1; }
[ -n "${PRACTICE:-}" ] || { mkdir -p "$HERE/$OUT" && tar czf "$HERE/$OUT/rows-$FROM.tar.gz" -C "$W" rows && cp "$W/steps.txt" "$HERE/$OUT/steps-$FROM.txt"; }
echo "SAFE DONE, unread"
