#!/bin/bash
# Plays the rivers of README.md. $0, offline. The same command goes on after a stop: a part that is whole is not played again.
#   run.sh TO FIRST COUNT CARDS TABLE...
# Sessions FIRST to FIRST + COUNT - 1 at each TABLE (formula, amateur, learned, gut, folk), EACH (default 10) at a time, on the cards CARDS (formula), CARDS + 1
# (amateur), CARDS + 2 (learned), CARDS + 3 (gut), CARDS + 4 (folk); SEED=N plays all of them on N (practice). TO/TABLE.jsonl is written when all its parts are there.
# FILE, TABLES: the file in the seat and its card groups. BIN: cargo's release folder. T: threads.
set -uo pipefail
: "${FILE:?}" "${TABLES:?}" "${BIN:?}"
TO=${1:?} FIRST=${2:?} COUNT=${3:?} CARDS=${4:?}; shift 4; mkdir -p "$TO"
F="$FILE?tables=$TABLES&read=never-all-in+near-all-in+tiny-first&map=1"; COUNCIL='salt=1&home=seat&pays=0.06&credit=7.5'; EACH=${EACH:-10}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$TO/steps.txt"; }
for t in "$@"; do
  # The kinds of model that are related to the table's players sit out. No kind was made from gut or folk.
  case $t in formula) k='&kinds=TDR' c=0 ;; amateur) k='&kinds=GTD' c=1 ;; learned) k='&kinds=GR' c=2 ;; gut) k='' c=3 ;; folk) k='' c=4 ;; *) echo "no table is called $t"; exit 1 ;; esac
  parts=()
  for ((n = FIRST; n < FIRST + COUNT; n += EACH)); do
    p="$TO/$t-$n.part"; parts+=("$p"); m=$((FIRST + COUNT - n)); [ "$m" -gt "$EACH" ] && m=$EACH
    [ -s "$p" ] && continue
    "$BIN/examples/council_river" --over "over:streets=river&blind=0.2&known=0.01@blueprint:$F" --guesses "35:over:streets=river&blind=0.35&known=0.01@blueprint:$F" --council "council:$F&$COUNCIL$k" --table "$t" --seed "${SEED:-$((CARDS + c))}" \
      --first "$n" --count "$m" --hands "${HANDS:-300}" --threads "${T:-4}" --mixes posterior,posterior+0.2 > "$p.now" 2> "$p.err" && mv "$p.now" "$p" && rm -f "$p.err" && log "$t $n" \
      || { log "$t $n FAILED: $(tail -c 300 "$p.err")"; exit 1; }
  done
  cat "${parts[@]}" > "$TO/$t.jsonl"
done
log "DONE $*"
