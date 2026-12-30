#!/bin/bash
# Step 2 of README.md: B with the learner beside B. $0, offline, 4 cores, nothing heavy beside it. What is there already isn't done again: the same command goes on after a stop.
#   bash step2.sh OUT strangers     the two strong strangers' lab files, by the recipe and the seeds of ../alone/among_strangers/files.sh, into OUT/strangers
#   bash step2.sh OUT tables        the five kinds, five weak ones at a table
#   bash step2.sh OUT among         two weak ones among three copies of a stranger, at the exam's three kinds
# OUT/room: `room` of the commit named in README.md. LAB: the folder with our lab file (../bold/fielded/run.sh train). BIN: the folder with practise and abstraction-build. PRACTICE=1: one round on the practice cards, never counted.
set -uo pipefail
ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); O=$(cd "${1:?}" && pwd); step=${2:?}; T=${THREADS:-4}; LAB=${LAB:-$HOME/bf/lab}; BIN=${BIN:-$HOME/bf/bin}; X=$O/strangers; cd "$O" || exit 1
R='read=never-all-in+near-all-in+tiny-first&map=1'; F="$LAB/five-time.bps?tables=$LAB/k60&$R"
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&rise=0.02&pull=1:1:0.03'; ARMS=${ARMS:-"$B,$B&answers=0.5"}
ROWS=step2; [ -n "${PRACTICE:-}" ] && ROWS=${ROWS_P:-practice}; mkdir -p "$ROWS"
log() { echo "$(date -u +%FT%TZ) answers $*" | tee -a steps.txt; }
play() { # NAME TABLE PEOPLE CARDS FIRST SESSIONS MORE...
  local out=$ROWS/$1 table=$2 people=$3 cards=$4 first=$5 n=$6; shift 6; [ -s "$out.csv" ] && return
  "$O/room" --file "$F" --arms "$ARMS" --table "$table" --tables "$people" --seed "$cards" --first "$first" --sessions "$n" --hands 300 --price 60 --threads "$T" "$@" --out "$out.part" > "$out.txt" 2>&1 < /dev/null \
    && mv "$out.part" "$out.csv" && log "$out $(head -1 "$out.txt")" || log "$out FAILED: $(tail -c 200 "$out.txt")"; }
case $step in
  strangers)
    mkdir -p "$X"; TREES=$ROOT/docs/research/runs/shared_tree
    for s in "stranger4 k40t 40 1320564 1320575 2000000 240" "stranger3 k10t 10 1320573 1320574 20000000 900"; do read -r name cards many cseed seed rounds seconds <<< "$s"; [ -s "$X/$name.bps" ] && continue
      "$BIN/abstraction-build" build --buckets "$many" --seed "$cseed" --threads "$T" --out "$X/$cards" > "$X/$cards.txt" 2>&1 || { log "CARDS $cards FAILED"; exit 1; }
      python3 -B "$TREES/spec.py" third "$X/$cards" "$TREES/trees.txt" "$T" > "$X/$name.json"
      LEAST_GB=0.7 "$BIN/practise" "$X/$name.json" "$seed" GTDR 0 "$rounds" 0 "$seconds" "$X/$name" > "$X/$name-train.txt" 2>&1 && mv "$X/$name-time.bps" "$X/$name.bps" && log "trained $name" || { log "TRAINING $name FAILED"; exit 1; }
    done ;;
  tables)
    rounds=${ROUNDS:-25}; [ -n "${PRACTICE:-}" ] && rounds=1
    for ((r = 0; r < rounds; r++)); do i=0; for t in formula amateur learned gut folk; do
      people=1316671; [ $t = folk ] && people=1317849; cards=$((1321391 + i)); i=$((i + 1)); [ -n "${PRACTICE:-}" ] && cards=1321388
      play "$t-$(printf %02d $r)" $t $people $cards $((100000 + 8 * r)) 8; done; done; log "tables: all rounds are through" ;;
  among)
    rounds=${ROUNDS:-10}; [ -n "${PRACTICE:-}" ] && rounds=1
    for ((r = 0; r < rounds; r++)); do for s in 3 4; do c=k10t; [ $s = 4 ] && c=k40t; i=0; for t in formula amateur learned; do
      cards=$((1321396 + i)); i=$((i + 1)); [ -n "${PRACTICE:-}" ] && cards=1321389
      play "among$s-$t-$(printf %02d $r)" $t 1316671 $cards $((100000 + 1000 * s + 10 * r)) 10 --weak 2 --strong "$X/stranger$s.bps?tables=$X/$c&$R"; done; done; done; log "among: all rounds are through" ;;
  *) echo "no step $step"; exit 1 ;;
esac
