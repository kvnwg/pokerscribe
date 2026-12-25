#!/bin/bash
# "Is the outside bot's file B better with search on the river?" (PLAN.md here). One free machine, $0. The same command goes on after a stop.
#   B="FILE.plcp?tables=DIR"  OUT=folder  TABLES="formula amateur learned"  [LAB="blueprint:FILE?tables=DIR&..."]  [T=4]  [START=0]  bash run.sh
# START: the first round, of 100 sessions each, when another machine plays the earlier ones.
# TABLES: ours (five of the lab file, needs LAB), copies (five of plain B), formula, amateur, learned. Every line it adds to OUT/lines.jsonl
# has one round of one table, both arms on the same cards.
set -uo pipefail
B=${B:?}; OUT=${OUT:?}; TABLES=${TABLES:?}; T=${T:-4}; SEED=${SEED:-1316681}; N=${N:-100}
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd); BIN=${BIN:-$ROOT/engine/target/release}; mkdir -p "$OUT"
ARMS="plcp:$B,over:streets=river&blind=0.2@plcp:$B"
for ((r = ${START:-0}; r < 100; r++)); do
  for t in $TABLES; do
    most=1600
    case $t in ours) k=1; table="strong:${LAB:?}"; most=2200;; copies) k=2; table="strong:plcp:$B"; most=2200;;
      formula) k=3; table=$t;; amateur) k=4; table=$t;; learned) k=5; table=$t; most=3200;; *) echo "no table $t"; exit 2;; esac
    most=${SESSIONS:-$most}; first=$((r * N)); [ $first -ge $most ] && continue
    n=$N; [ $((first + n)) -gt $most ] && n=$((most - first))
    grep -q "^{\"round\": \"$t-$first\"" "$OUT/lines.jsonl" 2>/dev/null && continue
    "$BIN/exam" play --seed "$SEED" --stream $k --table "$table" --arms "$ARMS" --sessions $n --first $first --hands 300 --keep $n --threads "$T" \
      > "$OUT/one-$t.json" 2> "$OUT/one-$t.err" || { echo "$(date -u +%H:%M) $t from $first FAILED: $(tail -c 300 "$OUT/one-$t.err")"; exit 1; }
    python3 -c 'import json, sys; print(json.dumps({"round": f"{sys.argv[1]}-{sys.argv[2]}", "table": sys.argv[1], **json.load(open(sys.argv[3]))}))' \
      "$t" $first "$OUT/one-$t.json" >> "$OUT/lines.jsonl" && echo "$(date -u +%H:%M) $t from $first"
  done
done
echo finished
