#!/bin/bash
# The review's judge on the real best file (big-tree-small, sha256 05a2ae68...): which setting of the leaf values gives up least, on
# the turn and on the flop, beside the plain file. No match, no money, one free machine.
#
#   on_big_tree.sh FILE TABLES OUT          FILE: the strategy file (either form). TABLES: the folder of its card tables, 200 groups
#
# Builds in a copy of the checkout (WORK, ~/search-judge by default), so nothing in the checkout changes. Then four parts, each in a
# file of its own, a row as soon as a flop or turn is done; `read.py` prints the tables:
#
#   turn       TURNS (6) turns in reraised pots or with a bet on the flop, solved to the end of the hand as the judge. Two figures: the opponent may
#              answer (`gives_up`), or stays as the solve has them (`against_fixed`, the question of `search quality --checks a`)
#   reraised   FLOPS (6) flops in reraised pots, judged with every turn and river card (2,352)
#   raised     FLOPS1 (3) flops of pots raised once, judged with 490 drawn ways to go on
#   limped     FLOPS0 (2) flops of pots nobody raised, judged the same way (the slowest: six to eleven times as many ends)
#
# A part that has all its rows is left out, so a broken run goes on with the part it was in. COMMIT: the code to build (the search
# road's of 26 December, 01:05 UTC, with the real chips at the leaves). SEED 1,318,345 is the review's own for the real file; for a trial take 1,318,344.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
[ $# -eq 3 ] || { sed -n 2,19p "$0"; exit 1; }
FILE=$(realpath "$1"); TABLES=$(realpath "$2"); mkdir -p "$3"; OUT=$(realpath "$3")
WORK=${WORK:-$HOME/search-judge}
COMMIT=${COMMIT:-681bcdecf}
SEED=${SEED:-1318345}
TURN_WAYS=${TURN_WAYS:-file,end@0.02,48/16/s60,48/16/s60@0.004,48/400/s200@0.004}
FLOP_WAYS=${FLOP_WAYS:-98:16:s60:fine,98:32:s200:fine,490:8:s200:fine}
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$WORK/target}
say() { echo "$(date -u +%T) $*" | tee -a "$OUT/steps.txt"; }

if [ ! -x "$CARGO_TARGET_DIR/release/examples/review_exact" ] || [ ! -x "$CARGO_TARGET_DIR/release/examples/review_turn" ]; then
    say "builds $COMMIT"
    git -C "$HERE" cat-file -e "$COMMIT^{commit}" 2>/dev/null || git -C "$HERE" fetch origin claude/search-road-1
    [ -e "$WORK/src" ] || git -C "$HERE" worktree add --detach "$WORK/src" "$COMMIT"
    cp "$HERE"/review_exact.rs "$HERE"/review_turn.rs "$WORK/src/engine/crates/search/examples/"
    (cd "$WORK/src/engine" && cargo build --release -p search --example review_exact --example review_turn)
fi
X=$CARGO_TARGET_DIR/release/examples
F=(--file "$FILE" --tables "$TABLES" --seed "$SEED")

# part NAME ROWS command...: runs it until there are so many rows. A half-done part is kept as NAME.old and played again from its first flop
# (the same seed gives the same flops).
part() {
    local n=$1 most=$2 p; shift 2
    [ "$(cat "$OUT/$n.jsonl" 2>/dev/null | wc -l)" -ge "$most" ] && { say "$n: there already"; return; }
    [ -s "$OUT/$n.jsonl" ] && mv "$OUT/$n.jsonl" "$OUT/$n.old"
    say "$n"; : > "$OUT/$n.jsonl"
    "$@" > "$OUT/$n.jsonl" 2> "$OUT/$n.err" & p=$!
    while kill -0 $p 2>/dev/null; do
        [ "$(wc -l < "$OUT/$n.jsonl")" -ge "$most" ] && { kill $p 2>/dev/null || true; }
        sleep 2
    done
    wait $p 2>/dev/null || true
    [ -s "$OUT/$n.jsonl" ] || { say "$n: no row, see $n.err"; tail -5 "$OUT/$n.err"; exit 1; }
}
part turn "${TURNS:-6}" "$X/review_turn" "${F[@]}" --spots 80 --least 1200 --exact 0.004 --fixed 1 --ways "$TURN_WAYS"
part reraised "${FLOPS:-6}" "$X/review_exact" fall "${F[@]}" --spots 80 --least 1500 --judge 2352 --ways "$FLOP_WAYS"
part raised "${FLOPS1:-3}" "$X/review_exact" fall "${F[@]}" --spots 80 --least 400 --most 900 --judge 490 --ways "$FLOP_WAYS"
part limped "${FLOPS0:-2}" "$X/review_exact" fall "${F[@]}" --spots 80 --most 399 --judge 490 --ways "$FLOP_WAYS"
say "done"
for n in turn reraised raised limped; do python3 "$HERE/read.py" --against file "$OUT/$n.jsonl"; done | tee "$OUT/tables.txt"
