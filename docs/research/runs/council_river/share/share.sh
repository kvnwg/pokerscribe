#!/bin/bash
# C with a smaller share of "any hand" (blind=0.05 instead of 0.2) under the council, on the rivers of "Search under the council". FROM=700 TO=750 [KIND=amateur] bash share.sh; needs ~/river-under, built.
set -uo pipefail
R=$HOME/river-under/docs/research/runs/council_river; KIND=${KIND:-amateur}; L=$HOME/river-share; mkdir -p "$L" "${OUT:=$PWD/docs/research/runs/council_river/share}"
sed 's/:\$S&\${x#/:over:streets=river\&${x#/' "$R/run.sh" > "$R/run-share.sh"; grep -q ':over:streets=river&${x#' "$R/run-share.sh" || { echo "the script didn't change"; exit 1; }
export FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps} BIN=$HOME/river-under/engine/target/release FORMS='share:blind=0.05&known=0.01' T=${T:-4}
K=${K:-}; for k in "$HOME/one-bot/k200" "$HOME/one-bot-second/k200" "$HOME/search-road/k200" "$HOME/own-plan-3-files/k200" "$HOME/river-under-files/k200" "$HOME/bots/k200" "$HOME/anchored-d-files/k200"; do [ -z "$K" ] && [ -s "$k/flop.abs" ] && K=$k; done; export TABLES=${K:?the 200 card groups}
for ((n = FROM; n < TO; n += 10)); do
  PART=10 bash "$R/run-share.sh" "$L/$KIND-$n" "$n" 10 1319171 "$KIND" > "$L/run.log" 2>&1 || { echo "$KIND $n FAILED: $(tail -c 300 "$L/run.log")"; exit 1; }
  gzip -9 -n -c "$L/$KIND-$n/$KIND.jsonl" > "$OUT/$KIND-$n.jsonl.gz" && echo "$(date -u +%T) $KIND $n"
done
echo "SHARE $KIND $FROM to $TO DONE, unread: commit $OUT"
