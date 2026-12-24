#!/bin/bash
# The free check (PLAN.md): one training on R+'s kind of card tables, one on the new kind, both of
# 200 groups, with today's trainer on 4 threads, an early file each. Then who beats whom, and the
# thinking step.
#   run.sh tables|train old|train new|match NAME A B DEALS SEED|think SESSIONS SEED [old]   (one at a time)
# FAST=1: the same with the fast trainer (8M rounds, folders old-fast and new-fast). It gets much further
# in the same minutes, so its files show what the thinking step does on better trained files.
# W: a folder outside the repo with 25 GB free. BIN: engine/target/release of this checkout.
# In a container of 16 GB the trainer needs noreserve.c, its first lines say why.
set -euo pipefail
W=${W:?}; BIN=${BIN:?}
READ='read=never-all-in+near-all-in'
X=${FAST:+-fast}
EARLY=${EARLY:-$([ -n "$X" ] && echo 4000000 || echo 20000000)}; LATE=${LATE:-$((EARLY * 2))}

file() { echo "$W/$1$X/strategy-$2.bps"; }

case $1 in
tables)
  "$BIN/abstraction-build" build --out "$W/k200" --buckets 200 --threads 4
  "$BIN/abstraction-build" build --out "$W/k200-second" --buckets 200 --seed 1317261 \
    --river-feature equity --turn-histogram equity --threads 4
  ;;
train)
  case $2 in old) CARDS=k200; SEED=1317268;; new) CARDS=k200-second; SEED=1317269;; esac
  D=$W/$2$X
  mkdir -p "$D"
  if [ -z "$X" ]; then
    # R+'s settings (docs/research/runs/phase8/trainer.json) with the dense layout. Its discounts end at 280M
    # and its pruning starts at 140M: both cut here as 2,048M is cut to this length.
    EVERY=$((LATE / 2048 * 7)); WARM=$((LATE / 2048 * 140))
    MORE="\"pruning\": {\"warmup\": $WARM, \"threshold\": -3000000.0, \"probability\": 0.95}"
  else                      # as fast64's longest file: 40 discounts, over by 27% of an eighth of the training
    EVERY=$((LATE / 8 * 27 / 100 / 40)); MORE='"every_hand": true'
  fi
  cat > "$D.json" <<JSON
{"players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": "$W/$CARDS", "training": {"seed": $SEED,
 "threads": 4, "compact_scale": 100.0, "regret_floor": -3100000.0, "linear": [$EVERY, $((EVERY * 40))],
 $MORE, "dense": {}}}
JSON
  cc -shared -fPIC -O2 -o "$W/noreserve.so" "$(dirname "$0")/noreserve.c"
  # The trainer ends with a checkpoint of the whole tree, 35 GB. So its end is far away, and it is
  # stopped here once the second file is written.
  LD_PRELOAD="$W/noreserve.so" "$BIN/blueprint" train --spec "$D.json" --dir "$D" --until 1000000000 --snapshots "$EARLY,$LATE" \
    --report-minutes 2 --streamed-export on > "$D/progress.jsonl" 2> "$D/err" &
  P=$!
  while kill -0 $P 2>/dev/null && ! grep -qs "strategy-$LATE.bps" "$D/stages.jsonl"; do sleep 1; done
  kill -9 $P 2>/dev/null || true
  wait $P 2>/dev/null || true
  # Situations nobody has met are empty: give their space back.
  for i in $EARLY $LATE; do fallocate --dig-holes "$(file "$2" $i)"; done
  ;;
match)      # A alone among five of B, each file with its own card tables
  "$BIN/blueprint" table-match --strategies "$4?$READ,$3?$READ" --map on --aivat off --deals "$5" --seed "$6" \
    --threads 4 --out "$W/$2.json" > "$W/$2.line"
  ;;
think)      # the thinking step on the old file, minus that file in the same seat, among five of ...
  OLD="$(file old $LATE)?tables=$W/k200&$READ&map=1"
  NEW="$(file new $LATE)?tables=$W/k200-second&$READ&map=1"
  TABLE=$NEW; [ "${4:-new}" = old ] && TABLE=$OLD
  "$BIN/exam" play --seed "$3" --stream 1 --table "strong:blueprint:$TABLE" \
    --arms "think:$OLD,blueprint:$OLD" --sessions "$2" --threads 4 | tee "$W/think-${4:-new}-$3$X.json"
  ;;
esac
