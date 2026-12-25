#!/bin/bash
# The lab test of ../PLAN.md: full search in pots of two against the plain file, priced at its forks (../../exam/thinker/README.md). $0, one free machine with 4 cores.
#   LIVE=... LIVE_TURN=... (the settings PLAN.md names)  L=folder of files.sh, with the outside bot's small file in L/B  FORKS=engine/target/release/examples/forks  bash match.sh ROW:FIRST:COUNT ...
# Every piece of numbers has its own file and is played once: the same command goes on after a stop. T threads, SEED for practice instead of the row's own.
set -uo pipefail
L=${L:?}; FORKS=${FORKS:?}; T=${T:-4}; OUT=${OUT:-$L/match}; mkdir -p "$OUT"
file() { echo "blueprint:$L/$1.bps?tables=$L/$1&read=never-all-in+near-all-in&map=1"; }
A=$(file base); O=$(file other); B="plcp:$L/B/B-small.plcp?tables=$L/B/buckets-200"
FULL="over:streets=flop+turn+river&live=${LIVE:?}&live-turn=${LIVE_TURN:?}&iters=300/1000&blind=0.2"
RIVER="over:streets=river&blind=0.2"
# row NAME: the plain file, the table, the seed, hands a number, pairs of play-outs, further options
row() {
  more=
  case $1 in
    strangers)   P=$A; TABLE="strong:$O"; S=1318931;;
    outside)     P=$A; TABLE="strong:$B"; S=1318932;;
    copies)      P=$A; TABLE=strong:same; S=1318933;;
    formula)     P=$A; TABLE=formula; S=1318934; more="--players 1316700";;
    amateur)     P=$A; TABLE=amateur; S=1318935; more="--players 1316700";;
    learned)     P=$A; TABLE=learned; S=1318936; more="--players 1316700";;
    fine-ours)   P=$B; TABLE="strong:$A"; S=1318937;;
    fine-other)  P=$B; TABLE="strong:$O"; S=1318938;;
    fine-copies) P=$B; TABLE=strong:same; S=1318939;;
    fine-learned) P=$B; TABLE=learned; S=1318940; more="--players 1316700";;
    *) echo "no row is called $1"; exit 1;;
  esac
}
for piece in "$@"; do
  IFS=: read -r name first count <<< "$piece"; row "$name"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
  "$FORKS" --plain "$P" --arms "$FULL@$P,$RIVER@$P" --table "$TABLE" --seed "${SEED:-$S}" --hands "${HANDS:-20}" --first "$first" --count "$count" --pairs "${PAIRS:-1000}" --ways own,all --threads "$T" $more \
    > "$f.new" 2> "$f.err" && mv "$f.new" "$f" || { echo "$(date -u +%FT%TZ) $piece FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
