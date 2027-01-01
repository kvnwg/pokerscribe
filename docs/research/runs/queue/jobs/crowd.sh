#!/bin/bash
# One pack of the whole evenings of ../../council/crowd/README.md (a crowd remembered from earlier evenings): @crowd K/17, in a tree of the commit that holds that page's plan. Every pack has every table and every line.
# Our file, its mend and its cards are taken by their sha256 from where the exams keep them. First 60 practice hands a table, whose rows must have the sha256 CHECK; then the pack. Its rows stay in $OUT, unread.
set -uo pipefail
CHECK=114e49053db59e0de9b453a569816bc684a08715ea6a41acf00fdc8cbe0b6d0b
AT=docs/research/runs/council/crowd/play.sh T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
place() { # WHAT SHA256 PLACE...: the first place that holds the very file
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { readlink -f "$x"; return 0; }; done; echo "MISSING: $what (sha256 $sha)" >&2; return 1; }
FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/*.bps ~/queue/rivers/bots/five/small.bps) || exit 1
PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/*.patch ~/queue/rivers/bots/five/big-raises.patch) || exit 1
RIVER=$(place "the card groups k200" 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 ~/abstraction/k200/river.abs ~/*/cards/k200/river.abs ~/queue/rivers/abstraction/k200/river.abs) || exit 1
CARDS=$(dirname "$RIVER")
[ "$(cat "$CARDS"/{flop,turn,river}.abs | sha256sum | cut -d ' ' -f 1)" = 367b49396f256c4df460f376146e0889b4bac9d3f350401877b23f3e7d880871 ] || { echo "MISSING: the flop's and the turn's groups of k200"; exit 1; }
export FIVE PATCH CARDS
PRACTICE=hands OUT=$T bash $AT 18/17 | tee "$T/said.txt"; got=$(tail -n 1 "$T/said.txt")
[ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
rm -f "$OUT"/*.csv "$OUT"/*.moves "$OUT"/*.part; bash $AT "$1" || exit 1
for c in formula amateur learned folk gut; do [ -s "$OUT/$c.csv" ] && [ -s "$OUT/$c.moves" ] || { echo "no rows of $c"; exit 1; }; done; echo "pack $1 is whole"
