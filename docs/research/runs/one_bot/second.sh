#!/bin/bash
# The second try (SECOND.md): the one bot with other ways of thinking under the council, on the sessions of rows.sh, so that every row is paired with the council's
# and with the first bot's. $0, a free machine with 4 cores, 15 GB of memory (it uses 2 to 3), about 8 GB of disk. From the repository's root:
#   KIND=amateur ARMS="open late" FROM=0 TO=30 bash docs/research/runs/one_bot/second.sh          the same command goes on after a stop and plays no session twice
# KIND: formula (sessions 0 to 94), amateur (0 to 81) or learned (0 to 99). TO isn't played itself. ARMS, one after the other for all the sessions:
#   open      full search, but it rests where the council is open          late      the same, only on the turn and the river
#   d         search that never makes a move that the file makes in fewer than 1 of 100 cases with that hand (known=0.01), d2 the same for bets and raises alone
#   d-open, d2-open    these two, and they rest where the council is open
#   full, council      the first try's two, to check that they come out the same
# The bot's file has to stand at ~/bots/big-tree/strategy.bps (or BIG_FILE=): the manager knows how. It never goes into a repository. Builds the engine and, if they aren't
# there, the 200 card groups (K200=, 10 minutes). No session begins after UNTIL. Packs UNREAD into docs/research/runs/one_bot/second/: commit that folder.
# PRACTICE=1: 4 sessions of 40 hands on the practice seed, never counted.
set -uo pipefail
KIND=${KIND:?formula, amateur or learned}; ARMS=${ARMS:?open, d-open, d2-open, late, d, d2}; HERE=$PWD/docs/research/runs/one_bot; L=${L:-$HOME/one-bot}; T=${T:-4}; W=$L/second; mkdir -p "$W"
case $KIND in formula) SEED=1319481 ALL=95;; amateur) SEED=1319482 ALL=82;; learned) SEED=1319483 ALL=100;; *) echo "KIND: formula, amateur or learned"; exit 1;; esac
FROM=${FROM:-0} TO=${TO:-$ALL} HANDS=300 P= UNTIL=${UNTIL:-2026-12-26T14:00:00Z}
[ "$TO" -le "$ALL" ] || { echo "$KIND has the sessions 0 to $((ALL - 1))"; exit 1; }
[ -z "${PRACTICE:-}" ] || { SEED=1319484 FROM=0 TO=4 HANDS=40 P=practice- UNTIL=2099-01-01T00:00:00Z; }
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}; K200=${K200:-$L/k200}
[ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE is another file"; exit 1; }
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p abstraction && cargo build --release -p exam --example forks) || exit 1
BIN=${BIN:-$PWD/engine/target/release}
[ -s "$K200/flop.abs" ] || "$BIN/abstraction-build" build --out "$K200" --buckets 200 --threads "$T" || exit 1
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/$P$KIND-steps.txt"; }

FILE="$BIG_FILE?tables=$K200&read=never-all-in+near-all-in&map=1"
COUNCIL="council:$FILE&salt=1&home=seat&pays=0.06&credit=7.5"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
say "engine $(git rev-parse --short HEAD), $KIND $FROM to $TO: $ARMS"
for arm in $ARMS; do
  case $arm in
    council) bot=$COUNCIL;;
    full) bot="both:$COUNCIL|$FULL@blueprint:$FILE";;
    open|late) bot="both:rest=$arm:$COUNCIL|$FULL@blueprint:$FILE";;
    d) bot="both:$COUNCIL|$FULL&known=0.01@blueprint:$FILE";;
    d-open) bot="both:rest=open:$COUNCIL|$FULL&known=0.01@blueprint:$FILE";;
    d2) bot="both:$COUNCIL|$FULL&known=0.01&only=raises@blueprint:$FILE";;
    d2-open) bot="both:rest=open:$COUNCIL|$FULL&known=0.01&only=raises@blueprint:$FILE";;
    *) echo "no arm is called $arm"; exit 1;;
  esac
  f=$W/$P$KIND-$arm-$FROM.jsonl; touch "$f"
  # A stop can cut the last line short: such a line goes, and its session is played again.
  python3 - "$f" << 'END' || exit 1
import json, sys
def whole(line):
    try: return line.endswith("\n") and "arms" in json.loads(line)
    except ValueError: return False
lines = [x for x in open(sys.argv[1]) if whole(x)]
open(sys.argv[1], "w").writelines(lines)
END
  minutes=$(python3 -c "from datetime import datetime as d, timezone as t; print(max(0, int((d.fromisoformat('$UNTIL'.replace('Z', '+00:00')) - d.now(t.utc)).total_seconds() / 60)))")
  "$BIN/examples/forks" --plain "blueprint:$FILE" --arms "$bot" --table "$KIND" --players 1316700 --seed $SEED --hands $HANDS --first "$FROM" --count $((TO - FROM)) \
    --pairs 300 --ways all --threads "$T" --done "$f" --minutes "$minutes" >> "$f" 2>> "$W/err.txt" || { say "FAILED: $arm"; tail -3 "$W/err.txt"; exit 1; }
  say "$KIND $arm from $FROM: $(wc -l < "$f") of $((TO - FROM)) sessions, odd $(python3 -c "import json, sys; print(sum(json.loads(x)['arms'][0]['odd'] for x in open(sys.argv[1])))" "$f")"
  [ -n "${PRACTICE:-}" ] || { mkdir -p "$HERE/second" && gzip -9 -n -c "$f" > "$HERE/second/$(basename "$f").gz" && cp "$W/$KIND-steps.txt" "$HERE/second/$KIND-steps-$FROM.txt"; }
done
echo "DONE, unread: commit $HERE/second"
