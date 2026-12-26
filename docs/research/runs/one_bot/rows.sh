#!/bin/bash
# The first real figures of the one bot with both (README.md): big-tree with the council, and with the council and full search, one of it among five weak players of one kind.
# $0, a free machine with 4 cores, 15 GB of memory, about 8 GB of disk. From the repository's root:
#   KIND=amateur bash docs/research/runs/one_bot/rows.sh          (formula, amateur or learned; the same command goes on after a stop and plays no session twice)
# First the bot's file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=): the manager knows how. It never goes into a repository.
# It builds the engine and the 200 card groups (10 minutes), plays sessions of 300 hands in the order of their numbers, begins none after UNTIL, plays those that have
# begun to their end (up to half an hour), and packs them UNREAD into docs/research/runs/one_bot/rows/KIND/. Commit that folder. Nothing else runs beside it.
# PRACTICE=1: 8 sessions of 40 hands on the practice seed, read at once, never counted.
set -uo pipefail
KIND=${KIND:?formula, amateur or learned}; HERE=$PWD/docs/research/runs/one_bot; L=${L:-$HOME/one-bot}; T=${T:-4}; mkdir -p "$L"
case $KIND in formula) SEED=1319481;; amateur) SEED=1319482;; learned) SEED=1319483;; *) echo "KIND: formula, amateur or learned"; exit 1;; esac
UNTIL=${UNTIL:-2026-12-26T08:30:00Z}; HANDS=300 COUNT=${COUNT:-400} NAME=$KIND
[ -z "${PRACTICE:-}" ] || { SEED=1319484 HANDS=40 COUNT=8 NAME=practice-$KIND UNTIL=2099-01-01T00:00:00Z; }
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; K200=${K200:-$L/k200}
[ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = "${SHA:-05a2ae68}" ] || { echo "$BIG_FILE is another file"; exit 1; }
(cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks) || exit 1
BIN=$PWD/engine/target/release
[ -s "$K200/flop.abs" ] || "$BIN/abstraction-build" build --out "$K200" --buckets 200 --threads "$T" || exit 1

# The two bots. The searcher is `full` of ../search_road/PLAN.md, setting for setting, and the council is today's best bot's.
FILE="$BIG_FILE?tables=$K200&read=never-all-in+near-all-in&map=1"
COUNCIL="council:$FILE&salt=1&home=seat&pays=0.06&credit=7.5"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@blueprint:$FILE"

f=$L/rows/$NAME.jsonl; mkdir -p "$L/rows"; touch "$f"
# A stop can cut the last line short: such a line goes, and its session is played again.
python3 - "$f" << 'END' || exit 1
import json, sys
whole = []
for line in open(sys.argv[1]):
    try:
        json.loads(line)
        whole.append(line if line.endswith("\n") else line + "\n")
    except ValueError:
        pass
open(sys.argv[1], "w").writelines(whole)
END
MINUTES=$(python3 -c "from datetime import datetime as d, timezone as t; print(max(0, int((d.fromisoformat('$UNTIL'.replace('Z', '+00:00')) - d.now(t.utc)).total_seconds() / 60)))")
echo "$(date -u +%FT%TZ) $NAME: $(wc -l < "$f") sessions there, $MINUTES minutes left to begin more, engine $(git rev-parse --short HEAD)" | tee -a "$L/rows/$NAME.steps.txt"
"$BIN/examples/forks" --plain "blueprint:$FILE" --arms "$COUNCIL,both:$COUNCIL|$FULL" --table "$KIND" --players 1316700 --seed "$SEED" --hands "$HANDS" --count "$COUNT" \
  --pairs 300 --ways all --threads "$T" --done "$f" --minutes "$MINUTES" >> "$f" 2> "$L/rows/$NAME.err" || { echo "FAILED"; cat "$L/rows/$NAME.err"; exit 1; }
echo "$(date -u +%FT%TZ) $NAME: $(wc -l < "$f") sessions there; $(cat "$L/rows/$NAME.err")" | tee -a "$L/rows/$NAME.steps.txt"
if [ -n "${PRACTICE:-}" ]; then python3 "$HERE/read.py" "$f"; exit; fi
mkdir -p "$HERE/rows/$KIND" && tar czf "$HERE/rows/$KIND/rows.tar.gz" -C "$L/rows" "$NAME.jsonl" && cp "$L/rows/$NAME.steps.txt" "$HERE/rows/$KIND/steps.txt"
echo "$KIND DONE, unread: commit $HERE/rows/$KIND"
