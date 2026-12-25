#!/bin/bash
# What does old knowledge cost? (README.md, "What a lag costs".) $0, 4 cores, 8 GB of memory. After strength.sh, whose stranger and settings it uses:
#   bash docs/research/runs/many_cores/lag.sh BLUEPRINT TABLES FOLDER
# 64 threads take turns on 4 cores, so the lag is the real machine's: 64 x MERGE_EVERY rounds. Three trainings as long as strength.sh's, merging every
# 1,024, 256 and 64 rounds, so the busiest rows change 76, 305 and 1,221 times. Each against the stranger, on strength.sh's deals.
set -euo pipefail
BIN=$1 K=$2 W=$3 ROUNDS=${ROUNDS:-5000000} DEALS=${DEALS:-1500000}; cd "$(dirname "$0")"
R="read=never-all-in+near-all-in"; K=$(realpath "$K") W=$(realpath "$W")
for x in 1024:1317808 256:1317809 64:1317810; do m=${x%:*} seed=${x#*:} name=lag-${x%:*}
  if [ ! -s "$W/$name.bps" ]; then
    mkdir -p "$W/$name"
    echo "{\"spec\":{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$K\",\"training\":{\"seed\":$seed,\"threads\":64,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128,\"linear\":[$((ROUNDS * 27 / 4000)),$((ROUNDS * 27 / 100))]}},\"sharing\":{\"patient\":true,\"merge_every\":$m,\"cores\":4},\"until\":$ROUNDS,\"every_minutes\":60.0}" > "$W/$name.json"
    "$BIN" --config "$W/$name.json" --checkpoint-dir "$W/$name" $([ -e "$W/$name/checkpoint.ckpt" ] && echo --resume) >> "$W/$name.jsonl"
    mv "$W/$name/strategy.bps" "$W/$name.bps"; rm -r "${W:?}/$name"
  fi
  for l in 0,1,1,1,1,1 1,0,0,0,0,0; do f=$W/match-stranger-$name-${l%%,*}
    [ -s "$f.json" ] || { "$BIN" table-match --strategies "$W/$name.bps?$R,$W/stranger.bps?$R" --lineup $l --deals "$DEALS" --seed 1317811 --threads 4 --aivat off --map on > "$f.part"; mv "$f.part" "$f.json"; }
  done
done
echo done
