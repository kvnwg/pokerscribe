#!/bin/bash
# The hands of D and D2 (README.md) on a free machine. $0, 4 cores, 15 GB of memory. One command, from the root of any checkout of this repository:
#   git fetch origin claude/anchored-1 && { [ -d ~/anchored-d2 ] || git worktree add --detach ~/anchored-d2 FETCH_HEAD; } && PART=d2-outside FROM=0 TO=700 bash ~/anchored-d2/docs/research/runs/anchored/full/helper.sh
# The same command goes on after a stop. A machine that plays D already has ~/anchored-d with D's first engine: it goes on with it, D is the same bot in both.
# PART (d2-... the same for D2, which is D with `only=raises`):
#   d-outside    big-tree among five of the outside bot; FROM and TO: a share of the 2,000 table numbers     needs the outside bot's small file
#   d-weak       the three weak kinds turn about, or one of them: KIND=formula, amateur or learned           needs nothing more
#   d-strangers  only on the machine that played `strangers` in the deciding test: the stranger is another one on every machine
#   d-look       `full` and D side by side, every fork by itself, 100 table numbers of `outside`             needs the outside bot's small file
#   d2-look      `full` and D2 in the same way
# It builds in its own checkout and writes in ~/anchored-d-files. From the deciding test's folder ~/search-road it only reads. While that test, or another count of hands, runs on this machine, it waits.
# The rows are packed UNREAD into docs/research/runs/anchored/full/rows/ of the checkout where the command was given: commit that folder.
set -uo pipefail
PART=${PART:?d2-outside, d2-weak, d2-strangers or d2-look, or d-... for D}; HOME_REPO=$(git rev-parse --show-toplevel) || exit 1
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../../.." && pwd); S=${S:-$HOME/search-road}; L=${L:-$HOME/anchored-d-files}; T=${T:-4}; mkdir -p "$L"
case $PART in d2-*) KNOWN="known=0.01&only=raises" UNTIL=${UNTIL:-2026-12-26T14:00:00Z};; *) KNOWN="known=0.01" UNTIL=${UNTIL:-2026-12-26T10:50:00Z};; esac      # UNTIL: no new piece after this
HANDS=${HANDS:-20} PAIRS=${PAIRS:-1000} EACH=${EACH:-50} PRACTICE=${PRACTICE:-4}
ENGINE=c71b0dc5ea4c4891ff8c78159e319bf2e1f93e77  # the engine folder all machines must have
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }

pieces() { for ((i = $2; i < $3; i += EACH)); do echo "$1:$i:$((i + EACH > $3 ? $3 - i : EACH))"; done; }
turns() { for ((i = $1; i < $2; i += EACH)); do for r in "${@:3}"; do echo "$r:$i:$((i + EACH > $2 ? $2 - i : EACH))"; done; done; }
case ${PART/#d2-/d-} in
  d-outside)   NEEDS=B; TABLE=outside; PIECES=$(pieces outside "${FROM:-0}" "${TO:-2000}");;
  d-weak)      NEEDS=; TABLE=${KIND:-formula}; PIECES=$(turns "${FROM:-0}" "${TO:-1000}" ${KIND:-formula amateur learned});;
  d-strangers) NEEDS=O; TABLE=strangers; PIECES=$(pieces strangers "${FROM:-0}" "${TO:-1000}");;
  d-look)      NEEDS=B; TABLE=look; PIECES=$(pieces look "${FROM:-0}" "${TO:-100}");;
  *) echo "PART: d2-outside, d2-weak, d2-strangers or d2-look, or d-... for D"; exit 1;;
esac
case ${KIND:-formula} in formula|amateur|learned) ;; *) echo "KIND: formula, amateur or learned"; exit 1;; esac
NAME=$PART${KIND:+-$KIND}${FROM:+-from-$FROM}

BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
[ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE is another file"; exit 1; }
[ "$(git -C "$ROOT" rev-parse HEAD:engine)" = $ENGINE ] && git -C "$ROOT" diff --quiet HEAD -- engine || { echo "the engine in $ROOT isn't the one of the plan (README.md)"; exit 1; }
[ "$NEEDS" != O ] || [ -s "$S/other.bps" ] || { echo "no stranger at $S/other.bps: the stranger is met only on the machine that played the row strangers"; exit 1; }
while [ -z "${NOWAIT:-}" ] && pgrep -f "search_road/programs/(helper|match|files)\.sh|examples/(forks|truth|hands_lab) " > "$L/others.txt"; do
  [ -n "${told:-}" ] || log "another test runs here (process $(tr '\n' ' ' < "$L/others.txt")): waiting"; told=1; sleep 20
done

FORKS=${FORKS:-$ROOT/engine/target/release/examples/forks}
[ -n "${NOBUILD:-}" ] || { log "building"; (cd "$ROOT/engine" && cargo build --release -p exam --example forks) || exit 1; }
K=$S/k200; [ -s "$K/flop.abs" ] || { K=$L/k200; [ -s "$K/flop.abs" ] || { log "the 200 card groups, 10 minutes"; (cd "$ROOT/engine" && cargo build --release -p abstraction) && "$ROOT/engine/target/release/abstraction-build" build --out "$K.new" --buckets 200 --threads "$T" && mv "$K.new" "$K"; } || exit 1; }
if [ "$NEEDS" = B ]; then
  BF=$S/B; [ -s "$BF/B-small.plcp" ] || { BF=$L/B; log "the outside bot's small file, about an hour"; bash "$ROOT/docs/research/runs/outside_bot/small/get.sh" "$BF" "$T" || exit 1; }
  B="plcp:$BF/B-small.plcp?tables=$BF/buckets-200"
fi
[ "$NEEDS" != O ] || O="blueprint:$S/other.bps?tables=$S/other&read=never-all-in+near-all-in&map=1"
BIG="blueprint:$BIG_FILE?tables=$K&read=never-all-in+near-all-in&map=1"
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
C="over:streets=river&blind=0.2&$KNOWN"

row() { # the table and seed of the deciding test, and D (or D2) with the same rule on the river alone beside it
  more="--players 1316700" arms="$FULL&$KNOWN@$BIG,$C@$BIG"
  case $1 in
    outside)   table="strong:$B" seed=1318932 more=;;
    look)      table="strong:$B" seed=1318932 more="--detail 1" arms="$FULL@$BIG,$FULL&$KNOWN@$BIG";;
    strangers) table="strong:$O" seed=1318931 more=;;
    formula)   table=formula seed=1318934;;
    amateur)   table=amateur seed=1318935;;
    learned)   table=learned seed=1318936;;
  esac
}
play() { # row, first table number, how many, file; SEED for practice
  row "$1"
  "$FORKS" --plain "$BIG" --arms "$arms" --table "$table" --seed "${SEED:-$seed}" --hands "$HANDS" --first "$2" --count "$3" --pairs "$PAIRS" --ways own,all --threads "$T" $more > "$4.new" 2> "$4.err" && mv "$4.new" "$4" && rm -f "$4.err"
}

P=$L/practice-${PART%%-*}-$TABLE.jsonl
[ -s "$P" ] || { log "practice, never counted: $TABLE, $PRACTICE table numbers"; SEED=1319651 play "$TABLE" 0 "$PRACTICE" "$P" || { log "the practice FAILED, see $P.err"; exit 1; }; }
python3 "$HERE/practice.py" "$P" | tee -a "$L/steps.txt"; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
case ${PART%%-*}-$TABLE in d-outside) mark=ce0ac6116b03;; d2-outside) mark=212575dd504d;; d-formula) mark=55dd49ff075a;; d2-formula) mark=10cb4d2469c5;; *) mark=;; esac      # what other machines played
[ -z "$mark" ] || [ "$HANDS-$PRACTICE-$PAIRS" != 20-4-1000 ] || [ "$(tail -1 "$L/steps.txt" | grep -o '[0-9a-f]*$')" = $mark ] || { log "STOP: this machine doesn't play as the others do, the mark should be $mark"; exit 1; }

mkdir -p "$L/rows/$NAME"; left=$(wc -w <<< "$PIECES")
for piece in $PIECES; do
  IFS=: read -r name first count <<< "$piece"; f=$L/rows/$NAME/$name-$first-$count.jsonl; left=$((left - 1))
  [ -s "$f" ] && continue
  [ "$(date -u +%FT%TZ)" \> "$UNTIL" ] && { log "stopped by the clock before $piece"; break; }
  from=$(date +%s); play "$name" "$first" "$count" "$f" || { log "$piece FAILED, see $f.err"; exit 1; }
  took=$(($(date +%s) - from)); log "$piece took $took s; $left pieces to go, about $((left * took / 60)) minutes"
done
to=$HOME_REPO/docs/research/runs/anchored/full/rows/$NAME; mkdir -p "$to"
tar czf "$to/rows.tar.gz" -C "$L/rows/$NAME" --exclude='*.new' --exclude='*.err' . && cp "$L/steps.txt" "$to/steps.txt"
log "PART $NAME DONE, unread: commit $to"
