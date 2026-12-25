#!/bin/bash
# Three candidates for a better guess of the others' hands (PLAN.md). One free machine, $0. The same command goes on after a stop.
#   OUT=folder STEP=choose|test|again B="FILE.plcp?tables=DIR" LAB="blueprint:FILE.bps?tables=DIR&read=...&map=1" STRANGER="blueprint:..." [SAFE=0.6 BLIND=0.1/0.3] [T=4] bash run.sh
# STEP=test needs the settings chosen: SAFE and BLIND. STEP=again plays the winner alone: WINNER="safe=0.6". TABLES: SEAT-OTHERS as in ../truth/run.sh, and lab-same.
set -uo pipefail
OUT=${OUT:?}; T=${T:-4}; N=${N:-50}; HANDS=30; ROOT=$(cd "$(dirname "$0")/../../../../../.." && pwd); BIN=${BIN:-$ROOT/engine/target/release/examples/truth}
S="streets=river"; mkdir -p "$OUT"; STRONG="B-ours lab-outside lab-stranger B-same lab-same"; WEAK="B-learned B-formula B-amateur lab-learned lab-formula lab-amateur"
case ${STEP:?} in
  choose) SEED=1316692; TABLES=${TABLES:-$STRONG}; MOST=750
    ALSO=("$S&blind=0.2&odd=raise" "$S&safe=0.3" "$S&safe=0.6" "$S&safe=0.9" "$S&blind=0.1/0.3" "$S&blind=0.1/0.5" "$S&blind=0.05/0.5");;
  test) SEED=1316693; TABLES=${TABLES:-$STRONG $WEAK}; MOST=${MOST:-1500}; ALSO=("$S&blind=0.2&odd=raise" "$S&safe=${SAFE:?}" "$S&blind=${BLIND:?}");;
  again) SEED=1316694; TABLES=${TABLES:-$STRONG $WEAK}; MOST=${MOST:-1500}; ALSO=("$S&${WINNER:?}");;
  pilot) SEED=1316695; TABLES=${TABLES:-$STRONG}; MOST=${MOST:-16}; ALSO=("$S&blind=0.2&odd=raise" "$S&safe=0.6" "$S&blind=0.1/0.3");;
  *) echo "STEP is choose, test, again or pilot"; exit 2;;
esac
for t in $TABLES; do
  most=$MOST; case " $WEAK " in *" $t "*) most=$((MOST / 2));; esac
  case $t in B-*) seat="plcp:${B#plcp:}";; lab-*) seat="blueprint:${LAB#blueprint:}";; *) echo "no table $t"; exit 2;; esac
  case ${t#*-} in formula|amateur|learned) others=${t#*-};; same) others=strong:same;; ours) others="strong:blueprint:${LAB#blueprint:}";;
    stranger) others="strong:blueprint:${STRANGER#blueprint:}";; outside) others="strong:plcp:${B#plcp:}";; *) echo "no table $t"; exit 2;; esac
  f=$OUT/$STEP-$t.jsonl; touch "$f"
  for ((i = 0; i < most; i += N)); do
    n=$N; [ $((i + n)) -gt "$most" ] && n=$((most - i))
    grep -q "^{\"first\": $i, " "$f" && continue
    "$BIN" "over:$S&blind=0.2@$seat" "$others" $SEED $i $n $HANDS "$T" 0.002 also "${ALSO[@]}" > "$OUT/one.jsonl" 2> "$OUT/one.err" \
      || { echo "$(date -u +%H:%M) $STEP $t from $i FAILED: $(tail -c 300 "$OUT/one.err")"; exit 1; }
    python3 -c 'import json, sys; a = sys.argv; print(json.dumps({"first": int(a[1]), "table": a[2], "step": a[3], "also": a[5:], "rows": [json.loads(x) for x in open(a[4])]}))' \
      $i "$t" "$STEP" "$OUT/one.jsonl" "${ALSO[@]}" >> "$f" && echo "$(date -u +%H:%M) $STEP $t from $i"
  done
done
echo "$(date -u +%H:%M) $STEP finished"
