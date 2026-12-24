#!/bin/bash
# Test 1 of README.md: somebody holds the council's file, acts weak and then strikes. The same command goes on after a stop.
#   FILE=mwi.bps TABLES=k60 OUT=folder EXTRA=way BIN=engine/target/release bash trick.sh        way: the second way of acting weak, README.md
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; mkdir -p "${OUT:?}/strikes"; cd "$OUT"; X="${BIN:?}/examples"
F="${FILE:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"; O='salt=1&home=seat&pays=0.06&credit=7.5'; WEAK=1316627
log() { echo "$(date -u +%FT%TZ) $*" >> steps.txt; }
run() { # its file, command
  local f=$1; shift; [ -s "$f" ] && return
  "$@" --out "$f.part" > "$f.log" 2>&1 && mv "$f.part" "$f" && log "$f" || log "$f FAILED: $(tail -c 200 "$f.log")"
}
WAYS="limps:1 ${EXTRA:?}"
run acts_gave.csv "$X/gifts" --file "$F" --who "${WAYS// /,}" --tables $WEAK --seed 1317784 --sessions 300 --hands 40 --price 100 --shown 400 --threads $T
for w in $WAYS; do n=${w//:/}
  run notes_$n.txt "$X/warm" --file "$F" --council "$O" --weak $w --tables $WEAK --seed 1317784 --sessions 100 --hands 5,10,20,40 --write 60 --odds odds_$n.txt --threads $T
  [ -s slots_$n.txt ] || python3 "$D/read.py" choose odds_$n.txt 8 > slots_$n.txt
done
P="council:$F&salt=1&home=seat&kinds=none&notes=off&gate=off"
strike() { # its file, against whom, slot
  [ -s "strikes/$1.csv" ] && return
  "$BIN/search" lbr6 --settings fcpa6 --against "$2" --play "$P" --deals 300 --first-deal $(($3 * 300)) --seed 1317785 --threads $T --deal-rows "strikes/$1.part" > "strikes/$1.log" 2>&1 \
    && mv "strikes/$1.part" "strikes/$1.csv" && log "$1" || log "$1 FAILED: $(tail -c 200 "strikes/$1.log")"
}
for k in 0 1 2 3 4 5 6 7; do
  strike plain_$k "$P" $k
  for w in $WAYS; do n=${w//:/}
    read -r _ s h < <(sed -n "$((k + 1))p" slots_$n.txt) || { log "$n: fewer than 8 sessions open"; continue; }
    strike ${n}_${k}_${s}_$h "$(for i in 1 2 3 4 5; do printf 'council:%s&%s&frozen=notes_%s.txt@%s@%s,' "$F" "$O" $n $s $h; done | sed 's/,$//')" $k
  done
done
for w in $WAYS; do n=${w//:/}
  run live_$n.csv "$X/faker" --file "$F" --council "$O" --how $w --fill 1 --wise 1 --tables $WEAK --seed 1317786 --sessions 48 --hands 300 --threads $T
done
log "test 1 ended"
