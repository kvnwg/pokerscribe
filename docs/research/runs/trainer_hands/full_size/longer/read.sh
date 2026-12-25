#!/bin/bash
# The lab's matches: every file alone among two strangers and one stranger among two of it, exactly over all hands, on the same deals (README.md). $0.
#   bash docs/research/runs/trainer_hands/full_size/longer/read.sh EVALUATOR TABLES OTHER_TABLES FOLDER NAME:MILLIONS...     for example quarter-1:27
# EVALUATOR: the audit's vec_lab with two sets of card tables (../../programs/two_tables.patch). FOLDER: lab.sh's. Then read.py FOLDER.
set -euo pipefail
V=$(realpath "$1") K=$(realpath "$2") KS=$(realpath "$3") W=$(realpath "$4"); shift 4
DEALS=${DEALS:-400000} N=$((DEALS / 4)); mkdir -p "$W/match"; cd "$W"
echo "{\"players\":3,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$K\",\"training\":{\"seed\":1,\"threads\":1,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":null,\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128}}" > spec3.json
S=$(ls stranger/file-*.bps | sort -V | tail -1)
for x in "$@"; do
  name=${x%:*} m=${x#*:}; file=$name/file-$(python3 -c "print(round($m * 1000000))").bps
  [ -s "match/$name-$m.done" ] && continue
  for i in 0 1 2 3; do
    "$V" duel --spec spec3.json --rows rows1.bin --second "$KS" --second-rows rows2.bin --pairs "$file:$S@2" --deals $N --from $((i * N)) --seed 1317832 \
      --each "match/$name-$m" > "match/$name-$m.$i.part" 2> "match/$name-$m.$i.err" &
    [ -s rows1.bin ] && [ -s rows2.bin ] || wait         # the first one makes the tables of hands
  done
  wait
  cat "match/$name-$m".?.part > "match/$name-$m.jsonl"
  [ "$(wc -l < "match/$name-$m.jsonl")" = 4 ] || { echo "$x failed"; tail -n 3 "match/$name-$m".?.err; exit 1; }
  rm "match/$name-$m".?.part "match/$name-$m".?.err; date -u +%T > "match/$name-$m.done"; echo "$x done"
done
