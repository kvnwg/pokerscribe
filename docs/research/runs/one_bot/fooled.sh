#!/bin/bash
# Can somebody who fools the notes get more out of the bot that sits the exam than out of today's best? FOOLED.md has the rule. $0, 4 cores, 6 GB of memory, C about 1.5 hours (E).
#   BOT=C BIN=.../examples bash docs/research/runs/one_bot/fooled.sh      from the repository's root; the same command goes on after a stop and plays nothing twice
# BOT=five: the new file `five` with D's thinking (FOOLED.md, "The plan for `five`"), notes and cards of its own, the council alone in the same rows.
# BOT=D: the same cards, half the hands, about 2.3 hours (E) with the faster search (FOOLED.md, "The size for `D`"); the council alone is taken from C's rows. PRACTICE=1: two sets of notes on practice cards, never counted.
set -uo pipefail
HERE=$PWD/docs/research/runs/one_bot; L=${L:-$HOME/one-bot}; K200=${K200:-$L/k200}; BOT=${BOT:?C, D or five}; BIN=${BIN:?the examples folder of the engine that plays the exam}
SEED=1319493 THINK=1319494 TRY=1319495 SETS=40 T=${T:-4} WHOSE=big-tree SUM=05a2ae68 NOTES=$L/fooled/notes.txt NOTED=367e56dd SLOTS=$HERE/fooled_slots.txt WORDS="salt=1&home=seat&pays=0.06&credit=7.5"
case $BOT in
  C) SEARCH="streets=river&blind=0.2&known=0.01" COUNT=12 SESSIONS=60 LONG=300;;
  D|five) SEARCH="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01" COUNT=6 SESSIONS=12 LONG=150;;
  *) echo "BOT=C, D or five"; exit 1;;
esac
# The council's words are those of the exam's settings-FIVE.json, all of them written out. They are the same council as the short ones.
[ "$BOT" != five ] || { WHOSE=five SUM=8853ca44 SEED=1319967 THINK=1319968 TRY=1319969 NOTES=$L/fooled/notes-five.txt NOTED=4f0c2464 SLOTS=$HERE/fooled_slots_five.txt WORDS="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"; }
BIG_FILE=${BIG_FILE:-$HOME/bots/$WHOSE/strategy.bps}
W=$L/fooled/$BOT; [ -z "${PRACTICE:-}" ] || { W=$L/fooled/practice-$BOT${TRIAL:-}; SEED=$TRY THINK=$TRY SETS=2 COUNT=2 SESSIONS=4 LONG=20; }
mkdir -p "$W/rows"; export RAYON_NUM_THREADS=1
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = "${SHA:-$SUM}" ] || { echo "$BIG_FILE isn't the bot's file: ask the manager"; exit 1; }
FILE="$BIG_FILE?tables=$K200&read=never-all-in+near-all-in+tiny-first&map=1"
SHUT="over:$SEARCH@blueprint:$FILE"
[ -s "$NOTES" ] || { "$BIN/warm" --file "$FILE" --council "$WORDS" --weak small:1 --tables 1316627 --seed 1319487 --sessions 40 --hands 5,10,20,40 --write 40 --odds "${NOTES/notes/odds}" --threads "$T" \
  --out "$NOTES.part" > "${NOTES/notes/warm}" && mv "$NOTES.part" "$NOTES"; } || exit 1
[ "$(sha256sum "$NOTES" | cut -c1-8)" = "$NOTED" ] || { echo "other notes than in the plan"; exit 1; }
play() {
  read -r who slot session hands <<< "$1"; f=$W/rows/$who-$slot.jsonl; [ -s "$f" ] && return
  open="open:$NOTES@$session@$hands"
  if [ "$who" = thinkers ]; then
    set -- --arms "council:$FILE&$WORDS,both:council:$FILE&$WORDS|$SHUT" --table "think:$SHUT" --seed $THINK --hands $LONG --first "$slot" --count 4
  else
    arms="$SHUT,$open:both:council:$FILE&$WORDS|$SHUT"; [ "$BOT" = D ] || arms="$arms,$open:council:$FILE&$WORDS"
    set -- --arms "$arms" --table "$who" --seed $SEED --hands 25 --first $((12 * slot)) --count $COUNT
  fi
  "$BIN/forks" --plain "blueprint:$FILE" "$@" --pairs 300 --ways all --threads 1 > "$f.part" 2>> "$W/err.txt" && mv "$f.part" "$f" && echo "$(date -u +%FT%TZ) $who $slot" >> "$W/steps.txt" ||
    { echo "$(date -u +%FT%TZ) FAILED: $who $slot" >> "$W/steps.txt"; return 255; }
}
export -f play; export BOT BIN FILE WORDS SHUT NOTES SEED THINK COUNT LONG W
echo "$(date -u +%FT%TZ) start, engine $(git -C "$BIN" rev-parse --short HEAD 2>/dev/null)" >> "$W/steps.txt"
{ head -$SETS "$SLOTS" | while read -r slot session hands; do echo "trap6 $slot $session $hands"; echo "fcpa6 $slot $session $hands"; done
  for first in $(seq 0 4 $((SESSIONS - 1))); do echo "thinkers $first 0 0"; done; } | xargs -d '\n' -P "$T" -I{} bash -c 'play "{}"' || { tail -3 "$W/steps.txt" "$W/err.txt"; echo "FOOLED FAILED"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then mkdir -p "$HERE/fooled/$BOT" && tar czf "$HERE/fooled/$BOT/rows.tar.gz" -C "$W" rows && cp "$W/steps.txt" "$HERE/fooled/$BOT/"; fi
echo "FOOLED DONE"
