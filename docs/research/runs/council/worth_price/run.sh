#!/bin/bash
# The steps of README.md. $0, offline. What is there already isn't played again, so the same command goes on after a stop.
#   L=folder of the lab file, W=folder for the rows, X=target/release/examples bash run.sh books|notes|strikes|check
# L holds mwi-1.bps and its card groups k60 (../planner/weak.sh's recipe). T: threads (4).
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); T=${T:-4}; O='salt=1&home=seat'
F="${L:?}/mwi-1.bps?tables=$L/k60&read=never-all-in+near-all-in&map=1"; mkdir -p "${W:?}"/{books,notes,strikes,check}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
# As in ../judge/run.sh: the table, the kinds asked, the players' seed, the cards' seed
ALL="G:TDR:1320321:1320302 T:GDR:1320321:1320303 D:GTR:1320321:1320304 R:GTD:1320321:1320305 formula:TDR:1316643:1320306 amateur:GTD:1316643:1320307 learned:GR:1316643:1320308"
AGREED="$O&log=on&pays=0.06&credit=900&agree=off&bluffs=agree"
case "${1:?}" in
books)   # the judge's sessions once more, with accounts that are written down and never run dry
  for a in $ALL; do IFS=: read -r table kinds players cards <<< "$a"
    for who in average agree; do
      words="$O&kinds=$kinds&pays=0.000001&credit=900"; from=0; if [ $who = average ]; then words="$words&agree=off"; else from=5000; fi
      out="$W/books/$table-$who"; [ -s "$out.txt" ] && continue
      "${X:?}/room" --file "$F" --arms "$words" --table $table --tables $players --seed $cards --first $from --sessions 40 --hands 300 --price 0 --threads $T --books "$out.part" > "$out.out" 2>&1 \
        && mv "$out.part" "$out.txt"; log "books $table $who: $(wc -l < "$out.txt") lines"
    done
  done;;
notes)   # somebody acts weak at five councils
  for how in small:1 gives:6; do n=${how//:/}; [ -s "$W/notes/$n.txt" ] && continue
    "${X:?}/warm" --file "$F" --council "$AGREED" --weak $how --tables 1316671 --seed 1320641 --sessions 40 --hands 5,10,20,40 --write 40 --odds "$W/notes/$n.odds" --threads $T --out "$W/notes/$n.part" > "$W/notes/$n.log" 2>&1 \
      && mv "$W/notes/$n.part" "$W/notes/$n.txt"
    python3 "$D/paper.py" choose "$W/notes/$n.odds" 16 > "$W/notes/$n.slots"; log "notes $n: $(wc -l < "$W/notes/$n.slots") sessions"
  done;;
strikes)
  strike() { for who in ${2//,/ }; do "${X:?}/robbed" --file "$F" --council "$AGREED" --settings $who --notes "$W/notes/$1.txt" --slots "$W/notes/$1.slots" --seed 1320642 --deals 80 --first $k --count 4 --plays 8 --threads $T \
    --to "$W/strikes/$1" >> "$W/strikes.log" 2>&1; log "strikes $1 $who from $k: $?"; done; }
  for k in 0 8 4 12; do
    "${X:?}/strike" --file "$F" --council plain --settings trap6,fcpa6,trap-half --seed 1320642 --deals 80 --first $k --count 4 --books 1 --threads $T --to "$W/strikes/plain" >> "$W/strikes.log" 2>&1; log "plain from $k: $?"
    strike gives6 trap6,trap-half; strike small1 trap6,fcpa6
  done;;
check)   # today's best form with real accounts, on the same cards
  for a in $ALL; do IFS=: read -r table kinds players cards <<< "$a"; [[ " formula amateur " = *" $table "* ]] || continue
    out="$W/check/$table"; [ -s "$out.csv" ] || "${X:?}/room" --file "$F" --arms "$O&kinds=$kinds&pays=0.06&credit=7.5&bold=0.19:1:agreed" --table $table --tables $players --seed $cards --first 0 --sessions 40 --hands 300 \
      --price 60 --threads $T --out "$out.csv" > "$out.txt" 2>&1; log "check $table: $?"
  done;;
esac
log "$* ended"
