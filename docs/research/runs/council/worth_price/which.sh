#!/bin/bash
# which.sh KIND|SHARE FILE CARDS BIN UNTIL: which moves are worth it alone, on any file (ALONE.md, "The real file"). $0, a free machine with 4 cores.
# FILE in its small form, CARDS its card groups (k200), BIN the folder that holds examples/{room,robbed,strike,warm}, UNTIL: no new piece after this hour (seconds since 1970).
# The same command goes on after a stop. OUT (~/which) gets pack/, which is all that has to be kept: read it with `python3 paper.py real FOLDER...`.
#   KIND   formula, amateur, learned, gut, folk: rounds of 8 sessions of 300 hands; every candidate move of the council that goes by the average, with every hand open.
#   SHARE  early, late, gives-early, gives-late: trap-all and trap6 against five open councils of the `agreed` way, taken apart decision by decision, and plain files on the same
#          80 deals a slot. It first plays the notes of ../alone/safer/strikes.sh once more, on the same seed: those don't say how surprised each kind was, and a log asks for that.
# The files read bets as in the rows that are there: with tiny-first at the weak tables (../alone/line.sh), without it in the strikes (../bold/prices/run.sh).
# MORE: words for both, usually &pull=1:1:0.03. GATE: words for the weak tables only, usually &rise=0.02. SMALL=1: a try of a few minutes.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); WHAT=${1:?}; UNTIL=${5:?}; T=${T:-4}; O=${OUT:-$HOME/which}; X=${4:?}/examples
F="${2:?}?tables=${3:?}&read=never-all-in+near-all-in"; B='salt=1&home=seat'; MORE=${MORE-&pull=1:1:0.03}; GATE=${GATE-&rise=0.02}
mkdir -p "$O"/pack/{weak,strikes,notes} "$O/work"; say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$O/steps.txt"; }
if [ "${SMALL:-0}" = 1 ]; then n=1 hands=100 rounds=2 deals=4 slots="0 4" S=1320692; else n=8 hands=300 rounds=60 deals=80 slots="0 4 8 12 1 5 9 13 2 6 10 14 3 7 11 15" S=""; fi
late() { [ "$(date +%s)" -ge "$UNTIL" ]; }
case $WHAT in
formula|amateur|learned|gut|folk)
  case $WHAT in formula) C=1320651;; amateur) C=1320652;; learned) C=1320653;; gut) C=1320654;; folk) C=1320655;; esac
  P=1316671; W=(--worth 240); [ $WHAT = folk ] && P=1317849; [[ $WHAT = gut || $WHAT = folk ]] && W=()      # players with moods can't be opened
  for r in $(seq 0 $((rounds - 1))); do f=$WHAT-$(printf %02d "$r"); [ -s "$O/pack/weak/$f.npz" ] && continue; late && break
    "$X/room" --file "$F+tiny-first&map=1" --arms "$B&log=on&pays=0.000001&credit=900&agree=off$MORE$GATE" --table $WHAT --tables $P --seed ${S:-$C} --first $((n * r)) --sessions $n --hands $hands --price 60 "${W[@]}" \
      --threads $T --log "$O/work/$f.log" --out "$O/work/$f.csv" > "$O/work/$f.txt" 2>&1 && python3 "$D/paper.py" slim GTDR "$O/work/$f.log" "$O/pack/weak/$f.npz" && rm "$O/work/$f.log" \
      && say "$f" || { say "$f FAILED: $(tail -c 300 "$O/work/$f.txt")"; exit 1; }
  done;;
early|late|gives-early|gives-late)
  how=small:1; [[ $WHAT = gives-* ]] && how=gives:6; h=${WHAT#gives-}; N=$O/pack/notes/$WHAT
  if [ ! -s "$N.slots" ]; then      # as in ../bold/prices/run.sh
    if [ $h = late ]; then hs=100 ss=24 pick=late; else hs=5,10,20,40 ss=40 pick=choose; fi
    "$X/warm" --file "$F&map=1" --council "$B&log=on&pays=0.06&credit=900&agree=off&bluffs=agree$MORE" --weak $how --tables 1316671 --seed 1320361 --sessions $ss --hands $hs --write $ss --odds "$N.odds" --threads $T \
      --out "$O/work/$WHAT.txt" > "$O/work/$WHAT.log" 2>&1 && python3 "$D/../bold/prices/read.py" $pick "$N.odds" 16 > "$O/work/slots" && mv "$O/work/slots" "$N.slots" && say "notes $WHAT" || { say "notes $WHAT FAILED"; exit 1; }
  fi
  for k in $slots; do for who in trap-all trap6; do f=${WHAT}_${who}_$k; [ -s "$O/pack/strikes/$f.npz" ] && continue; late && break 2
    grep -q "^$k " "$N.slots" || continue
    "$X/robbed" --file "$F&map=1" --council "$B&log=on&pays=0.06&credit=900&agree=off&bluffs=agree$MORE" --settings $who --notes "$O/work/$WHAT.txt" --slots "$N.slots" --seed ${S:-1320644} --deals $deals --first $k --count 1 \
      --plays 8 --threads $T --to "$O/work/$WHAT" >> "$O/work/strikes.txt" 2>&1 \
    && "$X/strike" --file "$F&map=1" --council plain --settings $who --seed ${S:-1320644} --deals $deals --first $k --count 1 --books 1 --threads $T --to "$O/work/plain" >> "$O/work/strikes.txt" 2>&1 \
    && cp "$O/work/$f.csv" "$O/work/plain_${who}_$k.csv" "$O/pack/strikes/" && python3 "$D/paper.py" slim GTDR "$O/work/$f.log" "$O/pack/strikes/$f.npz" && rm "$O/work/$f.log" \
    && say "$f" || { say "$f FAILED: $(tail -c 300 "$O/work/strikes.txt")"; exit 1; }
  done; done;;
*) echo "which kind or share?"; exit 1;;
esac
say "$WHAT ended: $(du -sm "$O/pack" | cut -f1) MB"
