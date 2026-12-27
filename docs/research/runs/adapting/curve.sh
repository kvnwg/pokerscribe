#!/bin/bash
# The learner's curves of PLAN.md, part 1. $0, offline, four cores. What is there already isn't done again, so the same command goes on after a stop.
#   bash curve.sh OUT train|eval NAME 'blueprint:FILE?read=never-all-in+near-all-in' CARDS
# PY: a python with torch and the engine's binding. ABR6: the abr6 program. HANDS="10000 100000": only these budgets.
# Step K: MANY=2 HANDS=1000000 GRIDS="before after" ... train, then ONLY=before and ONLY=after ... eval.
# Step H: AS=elsewhere ONLY=wide ... eval lab 'blueprint:BIG-TREE...' ITS-CARDS judges what was learned from the lab file against big-tree, under the name AS.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); O=$1; STEP=$2; NAME=$3; AGAINST=$4; CARDS=$5; PY=${PY:-python3}; mkdir -p "$O/runs" "$O/evals" "$O/logs"
POINTS=10000,100000,1000000; EVAL=${EVAL:-1319249}; SEEDS=${SEEDS:-1319241 1319242 1319243 1319244 1319245 1319246 1319247 1319248}
log() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
# How many deals judge a play: the first 10,000 of the 50,000 after at most 100,000 hands, because that play is far from zero.
deals() { [ -n "${DEALS:-}" ] && echo "$DEALS" || { [ "$1" -le 100000 ] && echo 10000 || echo 50000; }; }
# How many of the seeds a budget gets: short learning differs more from seed to seed, and costs nothing.
seeds() { [ -n "${MANY:-}" ] && { echo "$SEEDS" | tr ' ' '\n' | head -"$MANY"; return; }; case $1 in 10000|100000) n=8;; 1000000) n=4;; *) n=2;; esac; echo "$SEEDS" | tr ' ' '\n' | head -$n; }
case $STEP in
  train) # the longest first, four side by side
    grid() { case $1 in menu) echo menu;; wide) echo wide-t;; before) echo wide-t-before;; after) echo wide-t-after;; under) echo wide-t:open=4.9;; esac; } # before, after: step K; under: ../preflop_search/README.md, part 10
    one() { # HANDS SEED GRID
      local r="$O/runs/$NAME-$3-$1-$2"; [ -s "$r/done.json" ] && return
      "$PY" "$D/learn.py" --against "$AGAINST" --tables "$CARDS" --grid "$(grid "$3")" --hands "$1" --seed "$2" --points $POINTS --out "$r" >> "$O/logs/$NAME-$3-$1-$2.log" 2>&1 \
        && log "learned $NAME $3 $1 $2" || log "FAILED $NAME $3 $1 $2"
    }
    export -f one log grid; export O NAME AGAINST CARDS PY D POINTS OMP_NUM_THREADS=1
    for h in ${HANDS:-10000000 1000000 100000 10000}; do for s in $(seeds $h); do for g in ${GRIDS:-menu wide}; do echo "$h $s $g"; done; done; done | xargs -P "${CORES:-4}" -L 1 bash -c 'one "$@"' _ ;;
  eval) # the end of every run, sampled and greedy; of the longest runs the plays on the way too, and what a play is worth that has learned nothing. The same deals for all
    for r in "$O"/runs/"$NAME"-${ONLY:-}*/; do r=${r%/}; n=$(basename "$r"); h=$(cut -d- -f3 <<< "${n#"$NAME"}"); [ -s "$r/done.json" ] || continue
      for p in "$r"/policy-*.json; do k=$(basename "$p" .json); k=${k#policy-}; case $h-$k in "$h-$h"|10000-0|10000000-[1-9]*) ;; *) continue ;; esac
        for pick in sample greedy; do e="$O/evals/${AS:-$NAME}${n#"$NAME"}@$k-$pick"; [ -s "$e.json" ] && continue; [ $pick = greedy ] && [ "$k" != "$h" ] && continue
          "$ABR6" eval --policy "$p" --against "$AGAINST" --tables "$CARDS" --deals "$(deals "$k")" --seed "$EVAL" --threads "${CORES:-4}" --a6 off --pick $pick --out "$e.full" > "$e.log" 2>&1 \
            && python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); f=d["all_in_equity"]; json.dump({"bb_per_100": f["bb_per_100"], "error": f["se"], "hands": d["hands"], "actual": d["actual"], "by_seat": d["by_seat"], "illegal": [d["illegal_abr6"], d["illegal_target"]]}, open(sys.argv[2], "w"))' "$e.full" "$e.json" \
            && rm -f "$e.full" && log "played ${AS:-$NAME}${n#"$NAME"}@$k $pick" || log "FAILED $n@$k $pick: $(tail -c 200 "$e.log")"
        done; done; done ;;
  *) echo "no step $STEP"; exit 1 ;;
esac
