#!/bin/bash
# README.md here. $0, offline, four cores, about an hour. What is there already isn't done again, so the same command goes on after a stop.
#   bash learners.sh A|B|C
# SRC: a checkout of claude/people-kind-1 at e1747ef5d, its adapting.rs with CARDS up to 1_319_730; BIN: its built examples; PY: a python with torch and that engine's binding.
# FILES: the folder with mwi-160.bps and wide-160.bps; CARDS: their 36 card groups; OUT.
set -uo pipefail
STEP=$1; SRC=${SRC:?}; BIN=${BIN:?}; PY=${PY:?}; FILES=${FILES:?}; CARDS=${CARDS:?}; OUT=${OUT:?}; mkdir -p "$OUT"
HANDS=${HANDS:-1000000}; SESSIONS=${SESSIONS:-300}; PEOPLE=${PEOPLE:-1000}; TRAIN=${TRAIN:-1319711 1319712}; JUDGE=${JUDGE:-1319713}; SEATS=${SEATS:-1319714}
log() { echo "$(date -u +%FT%TZ) $*" >> "$OUT/steps.txt"; }
name() { echo "blueprint:$FILES/$1-160.bps?tables=$CARDS&read=never-all-in+near-all-in$2&map=1"; } # tree, more reading rules
learn() { # tree, the rule's name, the rule, seed
  local r="$OUT/$1$2-$4"; [ -s "$r/done.json" ] && return
  OMP_NUM_THREADS=1 "$PY" "$SRC/docs/research/runs/adapting/learn.py" --against "any:$(name "$1" "$3")" --grid wide-t --hands "$HANDS" --seed "$4" --out "$r" > "$r.log" 2>&1 && log "learned $1$2 $4" || log "FAILED learning $1$2 $4: $(tail -c 200 "$r.log")"
}
judge() { # tree, the rule's name, the rule, seed
  local f="$OUT/judged-$1$2-$4.csv"; [ -s "$f" ] && return
  "$BIN/moves" --policy "$OUT/$1$2-$4/policy-$HANDS.json" --five "$(name "$1" "$3")" --seed "$JUDGE" --sessions "$SESSIONS" --threads 4 --out "$f.part" > "${f%.csv}.txt" 2>&1 && mv "$f.part" "$f" && log "judged $1$2 $4" || log "FAILED judging $1$2 $4: $(tail -c 200 "${f%.csv}.txt")"
}
learners() { # the rule's name, the rule: four trainings side by side, then the hands to judge
  for s in $TRAIN; do for x in mwi wide; do learn $x "$1" "$2" "$s" & done; done; wait
  for s in $TRAIN; do for x in mwi wide; do judge $x "$1" "$2" "$s"; done; done
}
case $STEP in
  A) learners "" "" ;;
  C) learners -check +tiny-check ;;
  B) f="$OUT/people.csv"; [ -s "$f" ] || { "$BIN/adapting" --bots "mwi=$(name mwi "");wide=$(name wide "");mwi-check=$(name mwi +tiny-check);wide-check=$(name wide +tiny-check)" --who still,tiny:0:0:0:0,both:0:0:0:0 \
       --folk 1317857 --seed "$SEATS" --first 0 --sessions "$PEOPLE" --hands 1000 --ends 1000 --threads 4 --out "$f.part" > "$OUT/people.log" 2>&1 && mv "$f.part" "$f" && log "played the people" || log "FAILED the people: $(tail -c 200 "$OUT/people.log")"; } ;;
esac
