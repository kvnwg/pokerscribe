#!/bin/bash
# What a wrong guess of the others' hands costs search on the river (../TRUTH.md). One free machine, $0. The same command goes on after a stop.
#   OUT=folder TABLES="B-learned B-ours" B="FILE.plcp?tables=DIR" LAB="FILE.bps?tables=DIR&read=...&map=1" [STRANGER="..."] [T=4] bash run.sh
# TABLES: SEAT-OTHERS. SEAT: B or lab, whose file sits in the seat. OTHERS: formula, amateur, learned, same (five of itself), ours
# (five of our lab file, for B), stranger (five of the stranger, for lab), outside (five of B, for lab).
# NUMBERS: table numbers of 30 hands each, 1,500 for the two that decide and 750 for the others. Every table has a file of its own in OUT.
# AFTER: a command run after every part, to save the lines somewhere (split.sh).
set -uo pipefail
OUT=${OUT:?}; TABLES=${TABLES:?}; T=${T:-4}; SEED=${SEED:-1316685}; N=${N:-150}; HANDS=30
ROOT=$(cd "$(dirname "$0")/../../../../../.." && pwd); BIN=${BIN:-$ROOT/engine/target/release/examples/truth}; mkdir -p "$OUT"
for t in $TABLES; do
  case $t in B-learned|B-ours) most=1500;; *) most=750;; esac; most=${NUMBERS:-$most}
  case $t in B-*) seat="plcp:${B#plcp:}";; lab-*) seat="blueprint:${LAB#blueprint:}";; *) echo "no table $t"; exit 2;; esac
  case ${t#*-} in formula|amateur|learned) others=${t#*-};; same) others=strong:same;; ours) others="strong:blueprint:${LAB#blueprint:}";;
    stranger) others="strong:blueprint:${STRANGER:?}";; outside) others="strong:plcp:${B#plcp:}";; *) echo "no table $t"; exit 2;; esac
  touch "$OUT/$t.jsonl"
  for ((f = 0; f < most; f += N)); do
    n=$N; [ $((f + n)) -gt "$most" ] && n=$((most - f))
    grep -q "^{\"first\": $f, " "$OUT/$t.jsonl" && continue
    "$BIN" "over:streets=river&blind=0.2@$seat" "$others" "$SEED" $f $n $HANDS "$T" > "$OUT/one-$t.jsonl" 2> "$OUT/one-$t.err" \
      || { echo "$(date -u +%H:%M) $t from $f FAILED: $(tail -c 300 "$OUT/one-$t.err")"; exit 1; }
    python3 -c 'import json, sys; print(json.dumps({"first": int(sys.argv[1]), "table": sys.argv[2], "rows": [json.loads(x) for x in open(sys.argv[3])]}))' \
      $f "$t" "$OUT/one-$t.jsonl" >> "$OUT/$t.jsonl" && echo "$(date -u +%H:%M) $t from $f"
    [ -z "${AFTER:-}" ] || $AFTER "$t from $f"
  done
done
echo finished
