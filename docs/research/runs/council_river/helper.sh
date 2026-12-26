#!/bin/bash
# "Search under the council" (README.md) on another free machine: $0, 4 cores, 15 GB of memory. The one command stands on README.md; the same command goes on after a stop.
#   PART=learned|formula|amateur, FROM and TO: its sessions, 700 to 900. It plays ten at a time from TO downwards if DOWN=1, else from FROM upwards.
# It builds in the checkout it stands in, writes in ~/river-under-files, and packs whatever is whole, UNREAD, into docs/research/runs/council_river/under/ of the checkout
# where the command was given, after every ten sessions: commit that folder. A stop (Ctrl-C, kill) loses at most the ten that are being played.
set -uo pipefail
PART=${PART:?learned, formula or amateur}; HOME_REPO=$(git rev-parse --show-toplevel) || exit 1
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); S=${S:-$HOME/search-road}; L=${L:-$HOME/river-under-files}; T=${T:-4}; mkdir -p "$L/rows"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
export FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps} FORMS='known:known=0.01,raises:known=0.01&only=raises' T
[ -s "$FILE" ] || { echo "the bot's file isn't at $FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$FILE is another file"; exit 1; }
export BIN=${BIN:-$ROOT/engine/target/release}
[ -n "${NOBUILD:-}" ] || { log "building"; (cd "$ROOT/engine" && cargo build --release -p exam --example council_river) || exit 1; }
K=${K:-}; for k in "$S/k200" "$HOME/own-plan-3-files/k200" "$HOME/own-plan-2-files/k200" "$L/k200"; do [ -z "$K" ] && [ -s "$k/flop.abs" ] && K=$k; done
[ -n "$K" ] || { K=$L/k200; log "the 200 card groups, 10 minutes"; (cd "$ROOT/engine" && cargo build --release -p abstraction) && "$ROOT/engine/target/release/abstraction-build" build --out "$K.new" --buckets 200 --threads "$T" && mv "$K.new" "$K" || exit 1; }
(cd "$K" && printf '%s  %s\n' 668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc flop.abs 5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e turn.abs 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 river.abs | sha256sum -c --quiet) || { echo "$K: other card groups"; exit 1; }
export TABLES=$K
# One practice session, never counted, against the first machine's.
[ -s "$L/practice/$PART.jsonl" ] || { log "practice at $PART, never counted"; SEED=1319200 PART=10 bash "$HERE/run.sh" "$L/practice" 990 1 1319171 "$PART" || exit 1; }
python3 - "$L/practice/$PART.jsonl" "$HERE/known/under-$PART.jsonl" <<'P' | tee -a "$L/steps.txt"; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
import json, sys
a, b = (json.loads(open(p).readline()) for p in sys.argv[1:])
same = a["ways"] == b["ways"] and [(x["deal"], x["pot"], x["values"]) for x in a["rivers"]] == [(x["deal"], x["pot"], x["values"]) for x in b["rivers"]]
print(f"practice: {len(a['rivers'])} rivers, " + ("all as on the first machine" if same else "OTHER THAN ON THE FIRST MACHINE: stop and tell the manager"))
sys.exit(not same)
P
FROM=${FROM:-700} TO=${TO:-900}; blocks=($(seq "$FROM" 10 $((TO - 1)))); [ -z "${DOWN:-}" ] || blocks=($(seq $((TO - 10)) -10 "$FROM"))
to=$HOME_REPO/docs/research/runs/council_river/under; mkdir -p "$to"
for n in "${blocks[@]}"; do
  PART=10 bash "$HERE/run.sh" "$L/rows/$n" "$n" 10 1319171 "$PART" > "$L/run.log" 2>&1 || { log "$PART $n FAILED: $(tail -c 300 "$L/run.log")"; exit 1; }
  gzip -9 -n -c "$L/rows/$n/$PART.jsonl" > "$to/$PART-$n.jsonl.gz" && log "$PART $n"
done
log "PART $PART from $FROM to $TO DONE, unread: commit $to"
