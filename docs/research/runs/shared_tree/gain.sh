#!/bin/bash
# GAIN.md: a learner of a million hands against five of each file, with the two free rules for small bets and without. $0, four cores, about half an hour (estimated).
#   SRC=... PY=... FILES="six=/path/six-1.bps five=/path/five-1.bps" CARDS=/path/k60 OUT=/path bash gain.sh
# SRC: a checkout with this branch's engine AND claude/people-kind-1's (0078f907a), `moves` built in $BIN; PY: a python with torch and that engine's binding.
# What is there already isn't done again, so the same command goes on after a stop.
set -uo pipefail
SRC=${SRC:?}; BIN=${BIN:?}; PY=${PY:?}; FILES=${FILES:?}; CARDS=${CARDS:?}; OUT=${OUT:?}; mkdir -p "$OUT"
HANDS=${HANDS:-1000000}; SESSIONS=${SESSIONS:-300}; TRAIN=${TRAIN:-1319089 1319090}; JUDGE=${JUDGE:-1319091}; RULES=${RULES:-small-bets none}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
name() { local more=; [ "$2" = none ] || more="+$2"; echo "blueprint:${1#*=}?tables=$CARDS&read=never-all-in+near-all-in$more&map=1"; }
learn() { # name=file, the rule, seed
  local r="$OUT/${1%%=*}-$2-$3"; [ -s "$r/done.json" ] && return
  OMP_NUM_THREADS=1 "$PY" "$SRC/docs/research/runs/adapting/learn.py" --against "any:$(name "$1" "$2")" --grid wide-t --hands "$HANDS" --seed "$3" --out "$r" > "$r.log" 2>&1 && log "learned ${r##*/}" || log "FAILED learning ${r##*/}: $(tail -c 300 "$r.log")"
}
judge() {
  local r="${1%%=*}-$2-$3" f; f="$OUT/judged-$r.csv"; [ -s "$f" ] && return
  "$BIN/moves" --policy "$OUT/$r/policy-$HANDS.json" --five "$(name "$1" "$2")" --seed "$JUDGE" --sessions "$SESSIONS" --threads 4 --out "$f.part" > "${f%.csv}.txt" 2>&1 && mv "$f.part" "$f" && log "judged $r" || log "FAILED judging $r: $(tail -c 300 "${f%.csv}.txt")"
}
for rule in $RULES; do
  for s in $TRAIN; do for x in $FILES; do learn "$x" "$rule" "$s" & done; done; wait
  for s in $TRAIN; do for x in $FILES; do judge "$x" "$rule" "$s"; done; done
done
log "the learners are through"
