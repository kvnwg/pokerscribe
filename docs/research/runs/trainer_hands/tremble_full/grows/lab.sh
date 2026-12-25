#!/bin/bash
# The lab of README.md: trainings on one core each, then every file's matches. $0, 4 cores, 4 GB of memory. Goes on where it stopped.
#   bash docs/research/runs/trainer_hands/tremble_full/grows/lab.sh BLUEPRINT EVALUATOR TABLES OTHER_TABLES FOLDER train|play
# EVALUATOR: the audit's vec_lab with two sets of card tables (../../programs/two_tables.patch).
set -euo pipefail
BIN=$(realpath "$1") V=$(realpath "$2") K=$(realpath "$3") KS=$(realpath "$4"); mkdir -p "$5/match"; W=$(realpath "$5"); cd "$W"
LENGTHS=${LENGTHS:-"250000 1250000 6250000"} LAST=6250000 DEALS=${DEALS:-400000}
spec() { echo "{\"players\":3,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$1\",\"training\":{\"seed\":$2,\"threads\":1,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128,\"linear\":[$(($3 * 27 / 4000)),$(($3 * 27 / 100))]$4}}"; }
one() { # name, card tables, seed, rounds, the hand
  [ -s "$1/strategy.bps" ] && return; rm -rf "$1"; mkdir "$1"
  echo "{\"spec\":$(spec "$2" "$3" "$4" "$5"),\"until\":$4,\"every_minutes\":60.0,\"huge_pages\":false}" > "$1.json"
  "$BIN" --config "$1.json" --checkpoint-dir "$1" > "$1.jsonl" 2> "$1.err"; rm "$1/checkpoint.ckpt"; echo "$(date -u +%T) $1 trained"
}
hand() { [ "$1" = 0 ] || echo ",\"tremble\":{\"chance\":$1}"; }
train() { # one training's three ways at every length, each way on a core
  for e in 0 0.005 0.02; do (for n in $LENGTHS; do one "e$e-$1-$n" "$K" $((1318345 + $1)) "$n" "$(hand $e)"; done) & done
}
case $6 in
  train) one stranger "$KS" 1318348 $LAST "" & train 1; wait; train 2; wait; echo "$(date -u +%T) all trained" ;;
  play)
    spec "$K" 1 100000 "" > spec3.json; N=$((DEALS / 4))
    for n in 6250000 250000 1250000; do for e in 0 0.005 0.02; do for s in 1 2; do
      x=e$e-$s-$n; [ -s "match/$x.done" ] && continue
      for i in 0 1 2 3; do
        "$V" duel --spec spec3.json --rows rows1.bin --second "$KS" --second-rows rows2.bin --pairs "$x/strategy.bps:stranger/strategy.bps@2" --deals $N --from $((i * N)) --seed 1318349 \
          --each "match/$x" > "match/$x.$i.part" 2> "match/$x.$i.err" &
        [ -s rows1.bin ] && [ -s rows2.bin ] || wait         # the first one makes the tables of hands
      done; wait
      [ "$(cat "match/$x".?.part | wc -l)" = 4 ] || { echo "$x failed"; tail -n 3 "match/$x".?.err; exit 1; }
      date -u +%T > "match/$x.done"; echo "$(date -u +%T) $x played"
    done; done; done; echo "all played" ;;
esac
