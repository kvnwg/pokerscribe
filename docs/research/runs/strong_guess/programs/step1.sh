#!/bin/bash
# Step 1 of the strong guess on another machine: what each part of a wrong guess costs, with our best file in the seat. $0, 4 cores.
#   step1.sh FILE.bps CARD_TABLES OTHERS OUT [COUNT] [FIRST]
# FILE.bps is big-tree or its small form, CARD_TABLES its card tables. OTHERS: `outside:B-small.plcp:GROUPS` (the outside bot's small file and card groups, made by
# ../../outside_bot/small/get.sh), or a table of the truth program (`strong:same`, `formula:1316699`). COUNT table numbers of 30 hands (default 600), from FIRST (0).
# Goes on where it stopped. Build and rows: OUT. The last lines are the reading.
# Other questions by the same command: OPT (the searcher everything is held against), ALSO and TOLD (other searchers; TOLD know the others' real hands), ARMS
# (the guesses, all with OPT), LIBRARY, SOLVER, ATTACK=1 (what an attacker wins, worked out exactly), SEED, LABEL.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); BASE=0818f0ca8; SEED=${SEED:-1319202}
FILE=$(realpath "$1") TABLES=$(realpath "$2") OTHERS=$3; mkdir -p "$4"; OUT=$(cd "$4" && pwd) COUNT=${5:-600} FIRST=${6:-0} T=${T:-$(nproc)}
READ="read=never-all-in+near-all-in"; NAME="blueprint:$FILE?tables=$TABLES&$READ&map=1"
case $OTHERS in outside:*) IFS=: read -r _ b g <<< "$OTHERS"; OTHERS="strong:plcp:$(realpath "$b")?tables=$(realpath "$g")"; TAG=outside;; *) TAG=$(echo "$OTHERS" | tr -c 'a-z0-9\n' -);; esac
SUM=$(sha256sum "$D/strong_guess.patch" | cut -c1-8); BIN=$OUT/truth-$SUM
[ -x "$BIN" ] || { S=$OUT/src; rm -rf "$S"; mkdir -p "$S"; git -C "$ROOT" cat-file -e $BASE 2> /dev/null || git -C "$ROOT" fetch -q origin claude/search-road-1
  git -C "$ROOT" archive $BASE engine data | tar x -C "$S"; patch -s -p1 -d "$S" < "$D/strong_guess.patch"
  (cd "$S/engine" && CARGO_TARGET_DIR=$OUT/target cargo build --release -p exam --example truth); cp "$OUT/target/release/examples/truth" "$BIN"; }
ARMS=${ARMS:-$(python3 "$D/read.py" arms)}
read -ra LIST <<< "$ARMS"; OPT=${OPT:-"streets=river&blind=0.2"} ALSO=${ALSO:-} TOLD=${TOLD:-}
read -ra MORE <<< "${ALSO:+also $ALSO} ${TOLD:+told $TOLD} ${LIBRARY:+library $LIBRARY} ${SOLVER:+solver $SOLVER}"; FIRSTLY=(${ATTACK:+attack})
F=$OUT/$TAG-$SEED${LABEL:+-$LABEL}.jsonl; touch "$F"
# Whole lines only: a line that was cut off is played again.
python3 - "$F" <<'PY'
import json, sys
good = []
for line in open(sys.argv[1]):
    try: json.loads(line); good.append(line)
    except ValueError: pass
open(sys.argv[1], "w").writelines(good)
PY
for ((n = FIRST; n < FIRST + COUNT; n += 40)); do
  many=$((FIRST + COUNT - n < 40 ? FIRST + COUNT - n : 40))
  [ "$(python3 -c "import json,sys; print(sum($n <= json.loads(l)['number'] < $n + $many for l in open(sys.argv[1])))" "$F")" -ge $many ] && continue
  "$BIN" ${FIRSTLY[@]+"${FIRSTLY[@]}"} "over:$OPT@$NAME" "$OTHERS" "$SEED" "$n" "$many" 30 "$T" 0.002 ${MORE[@]+"${MORE[@]}"} reads "${LIST[@]}" > "$F.part"
  cat "$F.part" >> "$F"; rm "$F.part"
done
python3 "$D/read.py" "$F" --arms "$ARMS" --also "$ALSO ${TOLD:+$(printf 'truth,%s ' $TOLD)}"
