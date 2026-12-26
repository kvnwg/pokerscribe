#!/bin/bash
# ONE BOT, SECOND TRY: the council with a thinker under it that holds back unpractised moves, at the sessions of the first try (../README.md on claude/one-bot-1). $0, a free machine
# with 4 cores and 15 GB of memory. The bot's file has to stand at ~/bots/big-tree/strategy.bps. One command, from the root of any checkout of this repository:
#   git fetch origin claude/gifted-hypatia-gvgjrh claude/one-bot-1 claude/anchored-1 && git show origin/claude/gifted-hypatia-gvgjrh:docs/research/runs/one_bot/second/helper.sh > ~/one-bot-second.sh && KIND=amateur ARM=d2 FROM=0 TO=17 bash ~/one-bot-second.sh
# ARM: d2 (`full` with known=0.01 and only=raises), d (known=0.01), full, council (the council alone, to see that it is the first try's row to the last digit).
# FROM, TO: sessions of 300 hands, TO not included. The same command goes on after a stop and plays no session twice. The rows are packed UNREAD into
# docs/research/runs/one_bot/second/rows/ of the checkout where the command was given: commit that folder on your own branch. Nobody opens a row alone: the manager reads all of them once.
set -uo pipefail
KIND=${KIND:?formula, amateur or learned} ARM=${ARM:?d2, d, full or council} FROM=${FROM:?the first session} TO=${TO:?the session after the last}; T=${T:-4}
HOME_REPO=$(git rev-parse --show-toplevel) || exit 1
ONE=e86a5c799 THINK=fc32069de BASE=3b72769aa ENGINE=20f5d5a72a5dfd2fda9cdc6b13712147b9fd73b8      # the one bot, D2's search crate, and the engine folder that the two make together
W=${W:-$HOME/one-bot-2} L=${L:-$HOME/one-bot-second}; mkdir -p "$L/rows"
case $KIND in formula) SEED=1319481;; amateur) SEED=1319482;; learned) SEED=1319483;; *) echo "KIND: formula, amateur or learned"; exit 1;; esac
case $ARM in d2) MORE='&known=0.01&only=raises';; d) MORE='&known=0.01';; full|council) MORE=;; *) echo "ARM: d2, d, full or council"; exit 1;; esac
BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
[ -s "$BIG_FILE" ] && [ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "the bot's file isn't at $BIG_FILE, or it is another one: ask the manager"; exit 1; }

if [ ! -d "$W" ]; then
  git worktree add -q --detach "$W" "$ONE" || exit 1
  git -C "$W" diff --binary "$BASE" "$THINK" -- engine/crates/search | git -C "$W" apply --3way --index || exit 1
fi
[ "$(git -C "$W" rev-parse "$(git -C "$W" write-tree):engine")" = "$ENGINE" ] && git -C "$W" diff --quiet -- engine || { echo "the engine in $W isn't the one of this test"; exit 1; }
(cd "$W/engine" && cargo build --release -p exam --example forks) || exit 1
K=; for d in "${K200:-}" "$HOME/one-bot/k200" "$HOME/search-road/k200" "$HOME/anchored-d-files/k200" "$HOME/bots/k200" "$L/k200"; do [ -s "$d/flop.abs" ] && [ -s "$d/turn.abs" ] && [ -s "$d/river.abs" ] && K=$d && break; done
[ -n "$K" ] || { K=$L/k200; (cd "$W/engine" && cargo build --release -p abstraction) && "$W/engine/target/release/abstraction-build" build --out "$K" --buckets 200 --threads "$T" || exit 1; }

FILE="$BIG_FILE?tables=$K&read=never-all-in+near-all-in&map=1"
COUNCIL="council:$FILE&salt=1&home=seat&pays=0.06&credit=7.5"
THINKER="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2$MORE@blueprint:$FILE"
PLAYS="both:$COUNCIL|$THINKER"; [ "$ARM" != council ] || PLAYS=$COUNCIL
NAME=$KIND-$ARM-from-$FROM; f=$L/rows/$NAME.jsonl; touch "$f"
# A stop can cut the last line short: such a line goes, and its session is played again.
python3 - "$f" << 'PY' || exit 1
import json, sys
whole = []
for line in open(sys.argv[1]):
    try:
        json.loads(line)
        whole.append(line if line.endswith("\n") else line + "\n")
    except ValueError:
        pass
open(sys.argv[1], "w").writelines(whole)
PY
echo "$(date -u +%FT%TZ) $NAME: sessions $FROM to $((TO - 1)), $(wc -l < "$f") of them there" | tee -a "$L/rows/$NAME.steps.txt"
"$W/engine/target/release/examples/forks" --plain "blueprint:$FILE" --arms "$PLAYS" --table "$KIND" --players 1316700 --seed "$SEED" --hands 300 --first "$FROM" --count "$((TO - FROM))" \
  --pairs 300 --ways all --threads "$T" --done "$f" ${MINUTES:+--minutes $MINUTES} >> "$f" 2> "$L/rows/$NAME.err" || { echo "FAILED"; tail -5 "$L/rows/$NAME.err"; exit 1; }
echo "$(date -u +%FT%TZ) $NAME: $(wc -l < "$f") sessions there" | tee -a "$L/rows/$NAME.steps.txt"
to=$HOME_REPO/docs/research/runs/one_bot/second/rows/$NAME; mkdir -p "$to"
tar czf "$to/rows.tar.gz" -C "$L/rows" "$NAME.jsonl" && cp "$L/rows/$NAME.steps.txt" "$to/steps.txt"
echo "$NAME DONE, unread: commit $to"
