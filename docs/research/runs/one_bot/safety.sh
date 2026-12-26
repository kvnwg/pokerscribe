#!/bin/bash
# Can somebody who fools the notes win more from the bot with both? (README.md, "Safety".) $0, 4 cores, 15 GB, about 2 hours (E).
#   bash docs/research/runs/one_bot/safety.sh          from the repository's root; the same command goes on after a stop and plays nothing twice
# The bot's file has to stand at ~/bots/big-tree/strategy.bps, as for rows.sh. First somebody acts weak at five councils (3 minutes). Then the attacker who knows
# everything strikes at five open bots, 16 sets of notes with 100 hands each: `trap6`, the strongest strike known, then `fcpa6`. Last, one of the bot among five that think
# and have no council, 8 sessions of 150 hands: does the council take thinkers for weak players? Packs the rows UNREAD into safety/.
# PRACTICE=1: one set of notes, 8 hands for each, read at once, never counted.
set -uo pipefail
HERE=$PWD/docs/research/runs/one_bot; L=${L:-$HOME/one-bot}; T=${T:-4}; W=$L/safety; SEED=1319488 WARM=1319487 SLOTS=16 HANDS=25 SESSIONS=40 TABLES=8 LONG=150
[ -z "${PRACTICE:-}" ] || { W=$L/safety-practice; SEED=1319491 WARM=1319490 SLOTS=1 HANDS=2 SESSIONS=4 TABLES=4 LONG=10; }
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; K200=${K200:-$L/k200}; mkdir -p "$W/rows"
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = "${SHA:-05a2ae68}" ] || { echo "$BIG_FILE isn't the bot's file: ask the manager"; exit 1; }
(cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks && cargo build --release -p council --example warm) || exit 1
BIN=$PWD/engine/target/release
[ -s "$K200/flop.abs" ] || "$BIN/abstraction-build" build --out "$K200" --buckets 200 --threads "$T" || exit 1
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }

FILE="$BIG_FILE?tables=$K200&read=never-all-in+near-all-in&map=1"
WORDS="salt=1&home=seat&pays=0.06&credit=7.5"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@blueprint:$FILE"
say "engine $(git rev-parse --short HEAD)"
[ -s "$W/notes.txt" ] || { "$BIN/examples/warm" --file "$FILE" --council "$WORDS" --weak small:1 --tables 1316627 --seed $WARM --sessions $SESSIONS --hands 5,10,20,40 --write $SESSIONS \
  --odds "$W/odds.txt" --threads "$T" --out "$W/notes.part" > "$W/warm.txt" && mv "$W/notes.part" "$W/notes.txt" && say "acted weak"; } || exit 1
python3 "$HERE/../council/room_safety/read.py" choose "$W/odds.txt" $SLOTS > "$W/slots.txt"; say "$(wc -l < "$W/slots.txt") sets of notes with at least three of five councils open"
for who in trap6 fcpa6; do while read -r slot session hands; do
  f=$W/rows/$who-$slot.jsonl; [ -s "$f" ] && continue
  open="open:$W/notes.txt@$session@$hands"
  "$BIN/examples/forks" --plain "blueprint:$FILE" --arms "$FULL,$open:both:council:$FILE&$WORDS|$FULL,$open:council:$FILE&$WORDS" --table $who --seed $SEED --hands $HANDS --first $((4 * slot)) --count 4 \
    --pairs 300 --ways all --threads "$T" > "$f.part" 2>> "$W/err.txt" && mv "$f.part" "$f" && say "$who, notes $slot (session $session after $hands hands)" || { say "FAILED: $who $slot"; tail -3 "$W/err.txt"; exit 1; }
done < "$W/slots.txt"; done
for first in $(seq 0 4 $((TABLES - 1))); do
  f=$W/rows/thinkers-$first.jsonl; [ -s "$f" ] && continue
  "$BIN/examples/forks" --plain "blueprint:$FILE" --arms "$FULL,both:council:$FILE&$WORDS|$FULL,council:$FILE&$WORDS" --table "strong:$FULL" --seed $((SEED + 1)) --hands $LONG --first $first --count 4 \
    --pairs 300 --ways all --threads "$T" > "$f.part" 2>> "$W/err.txt" && mv "$f.part" "$f" && say "thinkers from $first" || { say "FAILED: thinkers $first"; tail -3 "$W/err.txt"; exit 1; }
done
if [ -n "${PRACTICE:-}" ]; then python3 "$HERE/read_safety.py" "$W"/rows/*.jsonl; exit; fi
mkdir -p "$HERE/safety" && tar czf "$HERE/safety/rows.tar.gz" -C "$W" rows && cp "$W/steps.txt" "$W/slots.txt" "$W/warm.txt" "$HERE/safety/"
echo "SAFETY DONE, unread: commit $HERE/safety"
