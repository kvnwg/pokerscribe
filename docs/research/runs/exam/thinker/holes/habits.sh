#!/bin/bash
# What a habit that anybody can have wins from our file: somebody sits among five copies of FILE and plays as FILE himself, but for one rule, for example "bet one big
# blind whenever you would check" (engine/crates/exam/src/tricks.rs). The forks say what he wins more than FILE would in his seat. $0. From the repository's root:
#
#   SEED=... FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/habits.sh
#
# MEND=+tiny-check: the five others read with that rule. FAIR=1: they also fold less to bets smaller than any they know (`fair:`). COUNT: table numbers of 500 hands (100). ARMS="bet=1bb raise=min": other habits. Read with ../read.py.
set -uo pipefail
: "${SEED:?a fresh seed}" "${FILE:?the strategy file}" "${CARDS:?its card tables}"
HERE=docs/research/runs/exam/thinker/holes; at() { echo "blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in$1&map=1"; }
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p exam --example forks) || exit 1
BIN=${BIN:-engine/target/release/examples}; mkdir -p $HERE/rows
ARMS=${ARMS:-bet=1bb donk=1bb bet=0.2 bet=2.5 big=1bb big=2.5 big=4 raise=min open=6 three=5 open=6+three=5 limp limp=4 bet=1bb+raise=min+open=6+three=5}
NAMES=""; for A in $ARMS; do NAMES="$NAMES,free:trick:$A:$(at "")"; done
OUT=$HERE/rows/habits${MEND:-}${FAIR:++fair}.jsonl
"$BIN/forks" --plain "$(at "")" --arms "${NAMES#,}" --table "strong:${FAIR:+fair:}$(at "${MEND:-}")" --seed $SEED --hands 500 --count "${COUNT:-100}" --pairs 300 --ways own,all --each no \
  --threads "${THREADS:-4}" > "$OUT.part" && mv "$OUT.part" "$OUT" && echo "$OUT" && python3 $HERE/../read.py "$(echo $ARMS | tr ' ' ,)" "$OUT"
