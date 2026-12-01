#!/bin/bash
# measure.sh: A3's measurements (docs/research/experiments.md, "A3"), on an idle machine.
# Speed in ABBA order (main, then every rule and storage, then the same again, then main),
# iterations to the target checked after every iteration, and warm starts. Writes results/.
#
#   MAIN: main's `fingerprint` example (A1's engine/crates/subgame/examples/fingerprint.rs)
#   A3:   the release directory of a build of the A3 branches (the last of the three has all)
#   SPOTS: the search's timing spots (spots.sh)
# Both builds with the same profile: A1's (lto = "fat", codegen-units = 1).
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${REPO:-$(cd "$HERE/../../../.." && pwd)}
MAIN=${MAIN:?the main build fingerprint example}
A3=${A3:?the A3 build release directory}
SPOTS=${SPOTS:?the timing spots}
O=${OUT:-$HERE/results}; mkdir -p "$O"
M=$A3/examples/methods
W=$A3/examples/warm
KEYS=("$REPO"/data/answer_keys/spots/*.json)
TURNS=("$SPOTS"/turn_s1.json "$SPOTS"/turn_s2p.json "$SPOTS"/turn_s4.json "$SPOTS"/turn_s5.json)
RIVERS=("$SPOTS"/river_s11.json "$SPOTS"/river_s12.json "$SPOTS"/river_s13.json)
RULES=dcfr,dcfr+,pcfr+,pdcfr+
# The search's own settings: turns to 2% with 300 iterations at most on 4 threads, rivers to
# 0.5% with 1,000 at most on 1 thread (search::Settings).
main_round() {
  "$MAIN" --threads 4 --repeats 3 "${KEYS[@]}" > "$O/main-keys-$1.tsv"
  "$MAIN" --threads 4 --repeats 1 --target 2 --max-iterations 300 "${TURNS[@]}" > "$O/main-turns-$1.tsv"
  "$MAIN" --threads 1 --repeats 3 --target 0.5 --max-iterations 1000 "${RIVERS[@]}" > "$O/main-rivers-$1.tsv"
}
a3_round() {
  for p in f64 f32; do
    "$M" --methods $RULES --precision $p --threads 4 --repeats 3 "${KEYS[@]}" > "$O/a3-keys-$p-$1.tsv"
    "$M" --methods $RULES --precision $p --threads 4 --repeats 1 --target 2 --max-iterations 300 "${TURNS[@]}" > "$O/a3-turns-$p-$1.tsv"
    "$M" --methods $RULES --precision $p --threads 1 --repeats 3 --target 0.5 --max-iterations 1000 "${RIVERS[@]}" > "$O/a3-rivers-$p-$1.tsv"
  done
}
main_round 1; a3_round 1; a3_round 2; main_round 2
"$M" --methods $RULES --threads 4 --exact "${KEYS[@]}" > "$O/exact-keys.tsv"
"$M" --methods $RULES --threads 4 --exact --target 2 --max-iterations 300 "${TURNS[@]}" > "$O/exact-turns.tsv"
"$M" --methods $RULES --threads 1 --exact --target 0.5 --max-iterations 1000 "${RIVERS[@]}" > "$O/exact-rivers.tsv"
# Warm starts on the answer keys: "changed" (before: IP's first sizes changed; after: the
# key's spot) and "added" (an IP bet of 0.4 pot added, as the search adds an opponent's size),
# each way of starting: σ played by the regrets (the default), Brown and Sandholm's (values,
# average and count), the earlier solve's regrets (transfer, scale 1 with the count; 0.1).
for sc in "" "--add 0.4"; do
  tag=$([ -z "$sc" ] && echo changed || echo added)
  "$W" --threads 4 --repeats 3 $sc --warm 4,16,prev "${KEYS[@]}" > "$O/warm-$tag-strategy.tsv"
  "$W" --threads 4 --repeats 3 $sc --warm 8,prev --regrets values --average --count "${KEYS[@]}" > "$O/warm-$tag-bs.tsv"
  "$W" --threads 4 --repeats 3 $sc --warm prev --regrets transfer:1 --count "${KEYS[@]}" > "$O/warm-$tag-transfer-count.tsv"
  "$W" --threads 4 --repeats 3 $sc --warm prev --regrets transfer:0.1 "${KEYS[@]}" > "$O/warm-$tag-transfer01.tsv"
done
# and on the search's turn spots, at its settings
"$W" --threads 4 --repeats 1 --add 0.4 --target 2 --max-iterations 300 --warm 4,16,prev "${TURNS[@]}" > "$O/warm-turns-strategy.tsv"
"$W" --threads 4 --repeats 1 --add 0.4 --target 2 --max-iterations 300 --warm prev --regrets transfer:1 --count "${TURNS[@]}" > "$O/warm-turns-transfer.tsv"
echo "measure done"
