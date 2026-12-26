#!/bin/bash
# The rows of ../DOUBT.md. $0, 4 cores, 4 GB of memory. The same command goes on after a stop and plays nothing twice.
#   ROWS="C-outside D-outside" bash docs/research/runs/real_strong/programs/doubt.sh        from the repository's root
# A row is C or D, and the table: outside, small, same, strays. PART=1/2: every second block of table numbers from the first, 2/2 the others, for two machines on one row.
# PRACTICE=1: a few hands on the practice seed, speed and spread alone. The rows aren't read here: they go into ../doubt/ for the branch.
# Files, or say where: BIG_FILE and K200 (the bot's), OUTSIDE (a folder with B-small.plcp and buckets-200, made by ../../outside_bot/small/get.sh), STRANGER and K10 (our small older stranger).
set -uo pipefail
ROOT=$PWD; HERE=$ROOT/docs/research/runs/real_strong; W=${W:-$HOME/doubt}; T=${T:-$(nproc)}; ROWS=${ROWS:?for example C-outside}; PART=${PART:-1/1}
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps} K200=${K200:-$HOME/one-bot/k200} OUTSIDE=${OUTSIDE:-$HOME/bots/outside} STRANGER=${STRANGER:-$HOME/bots/stranger/strategy.bps} K10=${K10:-$HOME/bots/stranger/k10}
SEED_C=SEED_C_HERE SEED_D=SEED_D_HERE; OUT=$W/rows
[ -z "${PRACTICE:-}" ] || { SEED_C=1319519 SEED_D=1319519 OUT=$W/practice; }
mkdir -p "$OUT"
stop() { echo "DOUBT FAILED: $*"; exit 1; }
right() { [ "$(sha256sum "$1" 2>/dev/null | cut -c1-8)" = "$2" ] || stop "$1 isn't the file it should be ($2...): ask the manager"; }
right "$BIG_FILE" 05a2ae68
SUM=$(git -C "$ROOT" rev-parse HEAD:engine | cut -c1-8); BIN=$W/doubt-$SUM
[ -x "$BIN" ] || { (cd "$ROOT/engine" && cargo build --release -p exam --example doubt) && cp "$ROOT/engine/target/release/examples/doubt" "$BIN"; } || stop "the engine wasn't built"
FILE="blueprint:$BIG_FILE?tables=$K200&read=never-all-in+near-all-in+tiny-first&map=1"
C="over:streets=river&blind=0.2&known=0.01@$FILE"
D="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$FILE"
for row in $ROWS; do
  case ${row#*-} in
    same) TABLE=same;;
    outside|strays) right "$OUTSIDE/B-small.plcp" 5f436fba; TABLE="plcp:$OUTSIDE/B-small.plcp?tables=$OUTSIDE/buckets-200"; [ "${row#*-}" = outside ] || TABLE="strays:STRAY_HERE:$TABLE";;
    small) right "$STRANGER" ae30338d; TABLE="blueprint:$STRANGER?tables=$K10&read=never-all-in+near-all-in&map=1";;
    *) stop "$row: outside, small, same or strays";;
  esac
  case ${row%%-*} in
    C) NAME=$C SEED=$SEED_C COUNT=1200 BLOCK=100 SHARES="0.2/0.2 0.2/0.35 0.2/0.5 0.2/0.05" DRAWS=1;;
    D) NAME=$D SEED=$SEED_D COUNT=D_COUNT_HERE BLOCK=40 SHARES="0.2/0.2 0.25/0.35 0.2/0.35 0.2/0.5" DRAWS=6;;
    *) stop "$row: C or D";;
  esac
  [ -z "${PRACTICE:-}" ] || { COUNT=$((BLOCK / 5)); BLOCK=$COUNT; }
  mkdir -p "$OUT/$row"
  for ((n = 0, k = 0; n < COUNT; n += BLOCK, k++)); do
    [ $((k % ${PART#*/} + 1)) -eq "${PART%/*}" ] || continue
    f=$OUT/$row/$n.jsonl; [ -s "$f" ] && continue
    # shellcheck disable=SC2086
    "$BIN" "$NAME" "$TABLE" $SEED $n $BLOCK 30 "$T" 8 $DRAWS shares $SHARES > "$f.part" 2>> "$W/err.txt" && mv "$f.part" "$f" && echo "$(date -u +%FT%TZ) $row $n" >> "$W/steps.txt" || stop "$row $n: $(tail -1 "$W/err.txt")"
  done
  if [ -n "${PRACTICE:-}" ]; then cat "$OUT/$row"/*.jsonl > "$OUT/$row.jsonl"; python3 -I "$HERE/programs/doubt.py" --spread "$OUT/$row.jsonl"; continue; fi
  mkdir -p "$HERE/doubt"; cat $(ls "$OUT/$row"/*.jsonl | sort -V) | gzip -9n > "$HERE/doubt/$row${PART:+$([ "$PART" = 1/1 ] || echo "-part${PART%/*}")}.jsonl.gz"
done
echo "DOUBT DONE: $ROWS"
