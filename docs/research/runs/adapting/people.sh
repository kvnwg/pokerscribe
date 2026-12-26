#!/bin/bash
# The people who learn: PLAN.md, part 2. $0, offline, four cores. A block of sessions that is there already isn't played again, so the same command goes on after a stop.
#   bash people.sh OUT A|B|C|D|E|G|H|N|O|Q|R|S (H: step G's half with the best bot)
# ADAPTING: folk's example `adapting`. FILE: big-tree-small. CARDS: the folder of its 200 card groups. TURNED (step E): the four habits as step C says, for example -1:1:1:-1.
set -uo pipefail
O=$1; STEP=$2; T=${CORES:-4}; mkdir -p "$O/people"
file="file=blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in&map=1"
best="best=council:$FILE?tables=$CARDS&read=never-all-in+near-all-in&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
mended="mended=${best#best=}"; mended=${mended/near-all-in/near-all-in+${MEND:-tiny-first}}
log() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
block() { # NAME BOTS WHO CARDS FIRST SESSIONS HANDS ENDS
  local out="$O/people/$1.csv"; [ -s "$out" ] && return
  "$ADAPTING" --bots "$2" --who "$3" --folk 1317857 --seed "$4" --first "$5" --sessions "$6" --hands "$7" --ends "$8" --threads "$T" --out "$out.part" > "$O/people/$1.log" 2>&1 \
    && mv "$out.part" "$out" && log "played $1" || log "FAILED $1: $(tail -c 200 "$O/people/$1.log")"
}
case $STEP in
  A) # the long sessions in blocks of 24, the coin's people in the first five of them; then the short ones
    for i in 0 1 2 3 4 5 6 7 8 9; do f=$((24 * i)); w=still,learn; [ $i -lt 5 ] && w=$w,coin; block "a-long-$f" "$file;$best" $w 1319250 $f 24 3000 300,1000,3000; done
    for i in 0 1 2 3 4 5 6 7; do f=$((10000 + 100 * i)); block "a-short-$f" "$file;$best" still,learn 1319250 $f 100 300 300; done ;;
  S) # step A's short sessions alone, where the time is short
    for i in 0 1 2 3 4 5 6 7; do f=$((10000 + 100 * i)); block "a-short-$f" "$file;$best" still,learn 1319250 $f 100 300 300; done ;;
  B) for i in 0 1 2 3; do block "b-$((1000 * i))" "$file" still,learn,coin 1319250 $((100000 + 1000 * i)) 1000 3000 300,1000,3000; done ;;
  C) for i in 0 1; do block "c-$((1000 * i))" "$file" still,fixed:1:0:0:0,fixed:-1:0:0:0,fixed:0:1:0:0,fixed:0:-1:0:0,fixed:0:0:1:0,fixed:0:0:-1:0,fixed:0:0:0:1,fixed:0:0:0:-1 1319251 $((1000 * i)) 1000 1000 1000; done ;;
  D) block d "$file" still,learn,coin 1319252 0 200 30000 300,1000,3000,10000,30000 ;;
  E) for i in 0 1 2 3; do block "e-$((25 * i))" "$file;$best" "still,fixed:$TURNED" 1319253 $((25 * i)) 25 1000 1000; done ;;
  G) block g-file "$file" still,big:0:0:0:0,big:1:1:0:0,tiny:0:0:0:0,both:0:0:0:0,both:1:1:0:0,one-tiny:0:0:0:0,one-both:0:0:0:0 1319256 1000 2000 1000 1000 ;;
  H) # the same against the best bot, the tiny bets first; then the best bot with step N's reading rules, on the same cards
    for i in 0 1 2 3; do block "g-tiny-$((25 * i))" "$file;$best" still,tiny:0:0:0:0,both:0:0:0:0 1319256 $((25 * i)) 25 1000 1000; done
    for i in 0 1 2 3; do block "g-mended-$((25 * i))" "$mended" still,tiny:0:0:0:0 1319256 $((25 * i)) 25 1000 1000; done
    for i in 0 1 2 3; do block "g-mended-both-$((25 * i))" "$mended" both:0:0:0:0 1319256 $((25 * i)) 25 1000 1000; done
    for i in 0 1 2 3; do block "g-big-$((25 * i))" "$file;$best" big:0:0:0:0,big:1:1:0:0,one-both:0:0:0:0 1319256 $((25 * i)) 25 1000 1000; done ;;
  N) # step N: the mends of the small bets, on step G's cards
    plain="blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in"
    block n "file=$plain&map=1;mended=$plain+small-bets&map=1;check=$plain+tiny-check&map=1;folds=$plain+small-folds&map=1" \
      still,tiny:0:0:0:0,both:0:0:0:0,one-tiny:0:0:0:0,fifth:0:0:0:0,quarter:0:0:0:0 1319256 1000 2000 1000 1000 ;;
  O) # step O: the narrower form, on fresh cards with other people
    plain="blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in"
    block o "file=$plain&map=1;tinybets=$plain+tiny-bets&map=1;check=$plain+tiny-check&map=1" still,tiny:0:0:0:0,both:0:0:0:0,one-tiny:0:0:0:0,least:0:0:0:0,tinyleast:0:0:0:0 1319259 5000 3000 1000 1000 ;;
  Q) # step Q: the last form, on fresh cards with other people
    plain="blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in"
    block q "file=$plain&map=1;check=$plain+tiny-check&map=1;first=$plain+tiny-first&map=1;tinybets=$plain+tiny-bets&map=1" still,tiny:0:0:0:0,both:0:0:0:0,one-tiny:0:0:0:0 1319260 10000 2000 1000 1000 ;;
  R) # step R: calls cut against raises before the flop that are bigger than the file knows
    first="blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1"
    block r "first=$first;big=big:$first" still,big:0:0:0:0,big:1:1:0:0,both:0:0:0:0 1319260 20000 2000 1000 1000 ;;
  *) echo "no step $STEP"; exit 1 ;;
esac
