#!/bin/bash
# Is a training that went on as good as one planned that long from the start? (README.md has the question and the rule.) $0, 4 cores, 4 GB of memory.
#   bash docs/research/runs/trainer_hands/full_size/longer/lab.sh BLUEPRINT TABLES OTHER_TABLES FOLDER STEP...     steps: short planned stranger low on
# Three players and all 200 card groups, one thread a training: a small table that gets as many visits to a situation as a full-size run.
set -euo pipefail
BIN=$(realpath "$1") K=$(realpath "$2") KS=$(realpath "$3"); mkdir -p "$4"; W=$(realpath "$4"); shift 4
LAST=${LAST:-27000000} SHORT=$((LAST / 3))                                  # as 1.6 billion rounds are to 4.8
FILES="$((SHORT * 3 / 2)),$((SHORT * 2)),$((SHORT * 5 / 2))"                # an hour of the real run each
LOW=-90000.0                                                                # a floor as near to the largest regrets as the full-size run's is
config() { # name, card tables, seed, scale, discounts' interval, their end, rounds, files on the way, floor
  mkdir -p "$W/$1"
  echo "{\"spec\":{\"players\":3,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$2\",\"training\":{\"seed\":$3,\"threads\":1,\"compact_scale\":$4,\"regret_floor\":${9:--3100000.0},\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128,\"linear\":[$5,$6]}},\"until\":$7,\"strategies\":{\"at\":[$8]},\"stage_prefix\":\"file\",\"every_minutes\":30.0}" > "$W/$1.json"
}
run() { # name, then more arguments for the trainer
  local n=$1; shift
  "$BIN" --config "$W/$n.json" --checkpoint-dir "$W/$n" $([ -e "$W/$n/checkpoint.ckpt" ] && echo --resume) "$@" >> "$W/$n.jsonl" 2>> "$W/$n.err"
}
for step in "$@"; do case $step in
  short) # the first third, with the discounts of a training that ends there
    for x in 1:1317827 2:1317828; do config "short-${x%:*}" "$K" "${x#*:}" 100.0 $((SHORT * 27 / 4000)) $((SHORT * 27 / 100)) "$SHORT" $((SHORT / 2)); run "short-${x%:*}" & done ;;
  low) # as short, with a floor near the largest regrets
    for s in ${SEEDS:-1 2}; do config "low-$s" "$K" $((1317826 + s)) 100.0 $((SHORT * 27 / 4000)) $((SHORT * 27 / 100)) "$SHORT" $((SHORT / 2)) $LOW; run "low-$s" & done ;;
  planned) # the whole length, with the discounts of a training that ends there
    for x in 1:1317827 2:1317828; do config "planned-${x%:*}" "$K" "${x#*:}" 100.0 $((LAST * 27 / 4000)) $((LAST * 27 / 100)) "$LAST" "$SHORT,$FILES"; run "planned-${x%:*}" & done ;;
  on) # from the first third's checkpoint: at 100 units a big blind, at 25, and at 25 with discounts that start again
    for s in ${SEEDS:-1 2}; do for x in ${WAYS:-quarter again same}; do case $x in
      same) l="100.0 $((SHORT * 27 / 4000)) $((SHORT * 27 / 100))";; quarter) l="25.0 $((SHORT * 27 / 4000)) $((SHORT * 27 / 100))";;
      again) l="25.0 $((LAST / 200)) $((LAST * 97 / 200))";; esac       # a third / 0.485: the first third then weighs what it weighs in a planned one
      n=$x-$s; config "$n" "$K" $((1317826 + s)) $l "$LAST" "$FILES"
      [ "$x" = same ] || sed -i "s/^{/{\"goes_on_from\":{\"iterations\":$SHORT,\"compact_scale\":100.0,\"linear\":[$((SHORT * 27 / 4000)),$((SHORT * 27 / 100))]},/" "$W/$n.json"
      [ -e "$W/$n/checkpoint.ckpt" ] || cp "$W/short-$s/checkpoint.ckpt" "$W/$n/"
      run "$n" & done; done ;;
  stranger) # sorts cards by other tables
    config stranger "$KS" 1317829 100.0 $((SHORT * 27 / 8000)) $((SHORT * 27 / 200)) $((SHORT / 2)) $((SHORT / 4)); run stranger & ;;
esac; done
wait
echo done
