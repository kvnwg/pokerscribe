#!/bin/bash
# The P check's readings (README.md, "What runs"), in its order: BR6, LBR6 fcpa6, LBR6-wide-T,
# the tables, the arena. Waits for train.sh to finish. Each step is skipped when its result is
# there, so the script can be stopped and started again. Big files stay in the scratch
# directory; results (small) are written to results/.
set -euo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
B=$S/bin/blueprint
L=$S/bin/lbr6
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
REPO=/home/user/pokerscribe
W=$(dirname "$(realpath "$0")")
OUT=$W/results
FB=$S/runs/lab/strategy-64000000.bps
FP=$S/files/purified-64000000.bps
mkdir -p "$OUT" "$S/files"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

until grep -q '"train":"done"' "$OUT/train.jsonl" 2>/dev/null; do sleep 60; done

# P: the purified file and its sha256.
if [ ! -f "$OUT/post.json" ]; then
  log post
  "$B" post-process --strategy "$FB" --out "$FP.tmp" --how purify > "$OUT/post.out" 2>&1
  mv "$FP.tmp" "$FP"
  echo "{\"base\":\"$(sha256sum "$FB" | cut -d' ' -f1)\",\"purified\":\"$(sha256sum "$FP" | cut -d' ' -f1)\"}" > "$OUT/post.json"
fi

br6() { # name, file
  [ -f "$OUT/br6-$1.json" ] && return
  log "br6-$1"
  "$B" respond --strategy "$2" --out "$S/files/br6-$1.bps" --iterations 256000000 --threads 4 \
     --seed 1302601 --value-hands 1000000 --value-seed 1302602 > "$OUT/br6-$1.json.tmp" 2> "$OUT/br6-$1.err"
  mv "$OUT/br6-$1.json.tmp" "$OUT/br6-$1.json"
  rm -f "$S/files/br6-$1.bps"
}
lbr() { # name, against, settings, deals, seed
  [ -f "$OUT/lbr6-$1.json" ] && return
  log "lbr6-$1"
  "$L" --against "blueprint:$2" --settings "$3" --deals "$4" --seed "$5" --threads 4 --load map \
     --out "$OUT/lbr6-$1.json.tmp" --deal-rows "$S/files/lbr6-$1.csv" > "$OUT/lbr6-$1.out" 2>&1
  gzip -kf "$S/files/lbr6-$1.csv" && mv "$S/files/lbr6-$1.csv.gz" "$OUT/"
  mv "$OUT/lbr6-$1.json.tmp" "$OUT/lbr6-$1.json"
}
TABLES=(mixed stations nits tags lags maniacs fish247)
tables() { # name, candidate, base, first seed
  local k t
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/tables-$1-$t.json" ] && continue
    log "tables-$1-$t"
    (cd "$REPO" && "$PY" tools/compare.py --shared-cards "$2" 60000 --base "$3" --tables "$t" --seed $(($4 + k)) \
       --jobs 4 --save "$S/files/tables-$1-$t.json" > "$OUT/tables-$1-$t.out" 2>&1)
    # The full save (every hand's figures, about 7 MB) stays in scratch; results/ keeps the
    # arguments and, for the pooled figures, each deck's sum of the "replayed 6 times" values.
    "$PY" "$W/reduce_tables.py" "$S/files/tables-$1-$t.json" "$OUT/tables-$1-$t.json.tmp"
    mv "$OUT/tables-$1-$t.json.tmp" "$OUT/tables-$1-$t.json"
  done
}
arena() { # name, base, arm
  [ -f "$OUT/arena-$1.json" ] && return
  log "arena-$1"
  "$B" table-match --strategies "$2,$3" --deals 400000 --seed 1302641 --threads 4 --map on \
     --out "$OUT/arena-$1.json.tmp" > "$OUT/arena-$1.out" 2>&1
  mv "$OUT/arena-$1.json.tmp" "$OUT/arena-$1.json"
}

br6 B "$FB"
br6 P "$FP"
for s in fcpa6:100000:1302611 wide-t:12000:1302612; do
  IFS=: read -r set deals seed <<< "$s"
  lbr "$set-B" "$FB" "$set" "$deals" "$seed"
  lbr "$set-N" "$FB?read=never-all-in" "$set" "$deals" "$seed"
  lbr "$set-P" "$FP" "$set" "$deals" "$seed"
  lbr "$set-NP" "$FP?read=never-all-in" "$set" "$deals" "$seed"
done
tables P "blueprint:$FP?map=1" "blueprint:$FB?map=1" 1302621
tables NP-N "blueprint:$FP?read=never-all-in&map=1" "blueprint:$FB?read=never-all-in&map=1" 1302631
arena P "$FB" "$FP"
arena NP-N "$FB?read=never-all-in" "$FP?read=never-all-in"
log done
