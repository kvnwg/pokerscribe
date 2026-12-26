#!/bin/bash
# Plays the rows of README.md. $0, offline. The same command goes on after a stop: a part that is whole is not played again.
#   MIXES=equal,posterior,equal+0.2 run.sh TO FIRST COUNT CARDS TABLE...
# Sessions FIRST to FIRST + COUNT - 1 at each TABLE (formula, amateur, learned, same), PART (default 20) at a time, on the cards CARDS (formula), CARDS + 1
# (amateur), CARDS + 2 (learned), CARDS + 3 (same); SEED=N plays all of them on N (practice). TO/TABLE.jsonl is written when all its parts are there.
# FORMS=known:known=0.01,raises:known=0.01&only=raises plays the other question ("Search under the council"): forms of river search, NAME:OPTIONS, beside today's.
# READING: how the file reads bets that its tree doesn't know (default: as our best bot does). PLAYERS: whose weak tables (a tuning seed of the exam's). FILE, TABLES: the file in the seat and its card groups. BIN: cargo's release folder.
set -uo pipefail
: "${FILE:?}" "${TABLES:?}" "${BIN:?}"; MIXES=${MIXES:-equal}
TO=${1:?} FIRST=${2:?} COUNT=${3:?} CARDS=${4:?}; shift 4; mkdir -p "$TO"
F="$FILE?tables=$TABLES&${READING:-read=never-all-in+near-all-in&map=1}"; COUNCIL='salt=1&home=seat&pays=0.06&credit=7.5'
S='over:streets=river&blind=0.2' forms=''; IFS=, read -ra each <<< "${FORMS:-}"; for x in "${each[@]}"; do forms+="${forms:+,}${x%%:*}:$S&${x#*:}@blueprint:$F"; done
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$TO/steps.txt"; }
for t in "$@"; do
  # The kinds of model that are related to the table's players sit out.
  case $t in formula) k='&kinds=TDR' c=0 ;; amateur) k='&kinds=GTD' c=1 ;; learned) k='&kinds=GR' c=2 ;; same) k='' c=3 ;; *) echo "no table is called $t"; exit 1 ;; esac
  parts=()
  for ((n = FIRST; n < FIRST + COUNT; n += ${PART:-20})); do
    p="$TO/$t-$n.part"; parts+=("$p"); m=$((FIRST + COUNT - n)); [ "$m" -gt "${PART:-20}" ] && m=${PART:-20}
    [ -s "$p" ] && continue
    "$BIN/examples/council_river" --over "$S@blueprint:$F" --council "council:$F&$COUNCIL$k" --table "$t" --seed "${SEED:-$((CARDS + c))}" --players "${PLAYERS:-1316671}" --first "$n" \
      --count "$m" --hands "${HANDS:-300}" --threads "${T:-4}" --mixes "$MIXES" ${forms:+--forms "$forms"} > "$p.now" 2> "$p.err" && mv "$p.now" "$p" && rm -f "$p.err" && log "$t $n" || { log "$t $n FAILED: $(tail -c 300 "$p.err")"; exit 1; }
  done
  cat "${parts[@]}" > "$TO/$t.jsonl"
done
log "DONE $*"
