#!/bin/bash
# Plays the middle bot of safety.sh's strikes again (the one with both and its notes open), after the mend of 26 December, 08:09 UTC (README.md, "The 26 odd ones").
# The same cards, dice, notes and settings, so its rows take the place of the old ones; the other two bots' rows stay as they are. $0, 4 cores, 35 minutes on a free machine.
#   bash docs/research/runs/one_bot/safety_again.sh        from the repository's root; the same command goes on after a stop
set -uo pipefail
HERE=$PWD/docs/research/runs/one_bot; L=${L:-$HOME/one-bot}; T=${T:-4}; W=$L/safety; BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; K200=${K200:-$L/k200}; mkdir -p "$W/again"
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = "${SHA:-05a2ae68}" ] || { echo "$BIG_FILE isn't the bot's file: ask the manager"; exit 1; }
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p exam --example forks && cargo build --release -p council --example warm) || exit 1
BIN=${BIN:-$PWD/engine/target/release/examples}
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/again.txt"; }
FILE="$BIG_FILE?tables=$K200&read=never-all-in+near-all-in&map=1"
WORDS="salt=1&home=seat&pays=0.06&credit=7.5"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@blueprint:$FILE"
[ -s "$W/notes.txt" ] || { "$BIN/warm" --file "$FILE" --council "$WORDS" --weak small:1 --tables 1316627 --seed 1319487 --sessions 40 --hands 5,10,20,40 --write 40 \
  --odds "$W/odds.txt" --threads "$T" --out "$W/notes.part" > "$W/warm.txt" && mv "$W/notes.part" "$W/notes.txt"; } || exit 1
for who in trap6 fcpa6; do while read -r slot session hands; do
  f=$W/again/$who-$slot.jsonl; [ -s "$f" ] && continue
  "$BIN/forks" --plain "blueprint:$FILE" --arms "open:$W/notes.txt@$session@$hands:both:council:$FILE&$WORDS|$FULL" --table $who --seed 1319488 --hands 25 --first $((4 * slot)) --count 4 \
    --pairs 300 --ways all --threads "$T" > "$f.part" 2>> "$W/err.txt" && mv "$f.part" "$f" && say "$who, notes $slot again" || { say "FAILED: $who $slot"; tail -3 "$W/err.txt"; exit 1; }
done < "$HERE/safety/slots.txt"; done
tar czf "$HERE/safety/again.tar.gz" -C "$W" again && cp "$W/again.txt" "$HERE/safety/" && echo "AGAIN DONE"
