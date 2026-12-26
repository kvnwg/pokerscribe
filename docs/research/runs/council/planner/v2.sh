#!/bin/bash
# V2's one lab test (V2_TEST.md), in steps. The same command goes on after a stop. $0, offline.
#   FILE=mwi.bps TABLES=k60 OUT=folder BIN=target/release bash v2.sh strikes      V2P's own notes and strikes. OUT is then the folder of room_safety/step1.sh, with its plain strikes
#   ... BLOCKS="200 240 280" bash v2.sh tables                                    40 sessions a block at each of the five kinds: V0, V1b, V2
#   ... BLOCKS="200 240 280" WHO=V2P bash v2.sh tables                            the same cards for V2P alone
#   ... bash v2.sh live                                                           the attacker who plans a session, at five live V2 (WHO=V2P: at those)
# v2.txt here holds the words: a line for each of V0, V1b, V2, V2P (name, a tab, words with the price), two with the same words play once; for `strikes` the price of V2P doesn't matter.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; mkdir -p "${OUT:?}/v2" "$OUT/strikes" "$OUT/live"; cd "$OUT"; X="${BIN:?}/examples"
F="${FILE:?}?tables=${TABLES:?}&read=never-all-in+near-all-in&map=1"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a v2-steps.txt; }
of() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$D/v2.txt"; }
[ $1 = strikes ] && WHO=V2P; [ $1 = live ] && WHO=${WHO:-V2}; WHO=${WHO:-V0 V1b V2}
for n in $WHO; do [ -n "$(of $n)" ] || { log "v2.txt has no $n yet"; exit 1; }; done
case "${1:?}" in
strikes)
  w=$(of V2P | sed 's/pays=[0-9.]*/pays=0.06/')      # as V1b's: the notes and an open hand don't hang on the account
  [ -s notes_v2.txt ] || { "$X/warm" --file "$F" --council "$w" --weak small:1 --tables 1316627 --seed 1317941 --sessions 40 --hands 5,10,20,40 --write 40 --odds odds_v2.txt --threads $T --out notes.part > warm.log 2>&1 && mv notes.part notes_v2.txt; log "acted weak"; }
  python3 "$D/../room_safety/read.py" choose odds_v2.txt 16 > slots_v2.txt; log "$(wc -l < slots_v2.txt) sessions opened"
  "$X/strike" --file "$F" --council "$w" --notes notes_v2.txt --slots slots_v2.txt --settings trap6 --seed 1317942 --deals 300 --first 0 --count 16 --threads $T --to strikes/v2 >> strikes.log 2>&1; log "trap6"
  "$X/strike" --file "$F" --council "$w" --notes notes_v2.txt --slots slots_v2.txt --settings fcpa6 --seed 1317942 --deals 300 --first 0 --count 8 --threads $T --to strikes/v2 >> strikes.log 2>&1; log "fcpa6";;
tables)
  for first in ${BLOCKS:?}; do for a in folk::1317849:1318610 formula:TDR:1316671:1318606 amateur:GTD:1316671:1318607 learned:GR:1316671:1318608 gut::1316671:1318609; do
    IFS=: read -r kind letters players cards <<< "$a"; f=v2/$kind-$(printf %03d $first)$([ "$WHO" = "V0 V1b V2" ] || echo -${WHO// /}).csv; [ -s "$f" ] && continue
    "$X/room" --file "$F" --arms "$(for n in $WHO; do python3 "$D/read.py" without "$(of $n)" "$letters"; done | awk '!seen[$0]++' | paste -sd,)" --table $kind --tables $players --seed $cards \
      --first $first --sessions ${SESSIONS:-40} --hands 300 --price 60 --threads $T --out "$f.part" > "$f.log" 2>&1 && mv "$f.part" "$f" && log "$f" || log "$f FAILED: $(tail -c 300 "$f.log")"
  done; done;;
live)
  for w in trap6 fcpa6; do [ -s live/plain/0/$w.csv ] || { mkdir -p live/plain/0; "$X/planner" --file "$F" --books 0 --who $w --seed 1318564 --sessions 40 --hands 300 --threads $T --to live/plain/0; }; done > live.log 2>&1; log "plain files"
  [ -s live/$WHO/0/plans_trap6_0.csv ] || { mkdir -p live/$WHO/0; "$X/planner" --file "$F" --council "$(of $WHO)" --who plans:trap6:0 --seed 1318564 --sessions 40 --hands 300 --threads $T --to live/$WHO/0; } >> live.log 2>&1; log "live $WHO";;
esac
log "$1 ended"
