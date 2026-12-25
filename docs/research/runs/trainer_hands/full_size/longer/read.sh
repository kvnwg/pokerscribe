#!/bin/bash
# The lab's matches: every file alone among two strangers and one stranger among two of it, exactly over all hands, on the same deals (README.md). $0.
#   bash docs/research/runs/trainer_hands/full_size/longer/read.sh EVALUATOR TABLES OTHER_TABLES FOLDER NAME:MILLIONS...     for example quarter-1:27
# With BESIDE=old the opponents are that file, with our own card tables, and the results go to match-old (question 6).
# EVALUATOR: the audit's vec_lab with two sets of card tables (../../programs/two_tables.patch). FOLDER: lab.sh's. Then read.py FOLDER.
set -euo pipefail
V=$(realpath "$1") K=$(realpath "$2") KS=$(realpath "$3") W=$(realpath "$4"); shift 4
DEALS=${DEALS:-400000} N=$((DEALS / 4)) B=${BESIDE:-stranger} M=match${BESIDE:+-$BESIDE} R2=rows2.bin; [ "$B" = stranger ] || { KS=$K R2=rows-$B.bin; }; mkdir -p "$W/$M"; cd "$W"
echo "{\"players\":3,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$K\",\"training\":{\"seed\":1,\"threads\":1,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":null,\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128}}" > spec3.json
S=$(ls "$B"/file-*.bps | sort -V | tail -1)
for x in "$@"; do
  name=${x%:*} m=${x#*:}; file=$name/file-$(python3 -c "print(round($m * 1000000))").bps
  [ -s "$M/$name-$m.done" ] && continue
  for i in 0 1 2 3; do
    "$V" duel --spec spec3.json --rows rows1.bin --second "$KS" --second-rows "$R2" --pairs "$file:$S@2" --deals $N --from $((i * N)) --seed 1317832 \
      --each "$M/$name-$m" > "$M/$name-$m.$i.part" 2> "$M/$name-$m.$i.err" &
    [ -s rows1.bin ] && [ -s "$R2" ] || wait         # the first one makes the tables of hands
  done
  wait
  cat "$M/$name-$m".?.part > "$M/$name-$m.jsonl"
  [ "$(wc -l < "$M/$name-$m.jsonl")" = 4 ] || { echo "$x failed"; tail -n 3 "$M/$name-$m".?.err; exit 1; }
  rm "$M/$name-$m".?.part "$M/$name-$m".?.err; date -u +%T > "$M/$name-$m.done"; echo "$x done"
done
