#!/bin/bash
# track.sh WHERE WHICH: the rows of README.md, step 1, before every hand what the notes and each guess say of every player. $0, 4 cores; the same line goes on where it stopped.
# WHERE: lab or real; or others, step 1b: the real files, with other strong files as guesses (OUTSIDE: the outside bot, BIG: big-tree). WHICH: practice or counted. ROOM: the program; OUT: where the rows go (~/ss/rows). The files: lab $LAB (~/ss/lab, ../mixed/files.sh), real $FIVE, $SECOND, $CARDS.
set -uo pipefail
WHERE=${1:?}; WHICH=${2:?}; ROOM=${ROOM:-$HOME/ss/bin/room}; O=${OUT:-$HOME/ss/rows}; LAB=${LAB:-$HOME/ss/lab}; CARDS=${CARDS:-$HOME/thinker-exam/cards}; mkdir -p "$O"
case $WHERE in
lab) R="read=never-all-in+near-all-in&map=1"; F="$LAB/ours.bps?tables=$LAB/k60&$R"; S="$LAB/stranger3.bps?tables=$LAB/k10t&$R"; card=1320921;;
real) F="${FIVE:-$HOME/bots/five/strategy.bps}?tables=$CARDS/k200&read=never-all-in+near-all-in+tiny-first&map=1&patch=${PATCH:-$HOME/bots/five/big.patch}?from=1.6"; S="${SECOND:-$HOME/bots/second/strategy.bps}?tables=$CARDS/k200-second&read=never-all-in+near-all-in&map=1"; card=1320923;;
others) O2=read=never-all-in+near-all-in; F="${FIVE:-$HOME/bots/five/strategy.bps}?tables=$CARDS/k200&$O2+tiny-first&map=1&patch=${PATCH:-$HOME/bots/five/big.patch}?from=1.6"; S="${SECOND:-$HOME/bots/second/strategy.bps}?tables=$CARDS/k200-second&$O2&map=1"
  B="${BIG:-$HOME/bots/big-tree/strategy.bps}?tables=$CARDS/k200&$O2&map=1"; X="plcp:${OUTSIDE:-$HOME/thinker-exam/B/B-small.plcp}?tables=${OUTSIDE_CARDS:-$HOME/thinker-exam/B/buckets-200}&map=1"; ALSO="big=$B;second=$S;out=$X"; card=1320925;;
*) echo "lab, real or others"; exit 1;; esac
case $WHICH in practice) n=1; exam=140000; folk=120000;; counted) n=2; exam=150000; folk=130000; card=$((card + 1));; *) echo "practice or counted"; exit 1;; esac
GUESSES="1:0.02;1:0.05;1:0.1;0.8:0;0.8:0.02;0.8:0.05;0.8:0.1;0.6:0;0.6:0.02;0.6:0.05;0.6:0.1;0.4:0;0.4:0.02;0.4:0.05;0.4:0.1"
play() { # name, kinds, weak ones, who sits in the other chairs, players, their seed, first session, sessions
  local f=$O/$WHERE-$WHICH-$1; [ -s "$f.csv" ] && return
  "$ROOM" --file "$F" --strong "$4" --weak "$3" --table "$5" --tables "$6" --seed $card --first "$7" --sessions "$8" --hands "${HANDS:-300}" --price 0 --threads "${T:-4}" \
    --arms "salt=1&home=seat${2:+&kinds=$2}&moves=off" --flat "$GUESSES" ${ALSO:+--also "$ALSO"} --every 1 --track "$f.part" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" || { echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps"; exit 1; }
  echo "$(date -u +%FT%TZ) $WHERE $WHICH $1" >> "$O/steps"
}
[ "$WHERE" = others ] && GUESSES="1:0.02"
play strong "" 0 "$S" folk 1317859 0 $((24 * n))
[ "$WHERE" = others ] && { play strong-out "" 0 "$X" folk 1317859 0 $((24 * n)); play strong-big "" 0 "$B" folk 1317859 0 $((24 * n)); }
play folk "" 3 "$S" folk 1317859 $folk $((20 * n))
play formula TDR 3 "$S" formula 1316671 $exam $((20 * n))
play amateur GTD 3 "$S" amateur 1316671 $exam $((20 * n))
play learned GR 3 "$S" learned 1316671 $exam $((20 * n))
play gut "" 3 "$S" gut 1316671 $exam $((20 * n))
play copies "" 0 "$F" folk 1317859 1000 $((8 * n))
echo "$(date -u +%FT%TZ) $WHERE $WHICH WHOLE" >> "$O/steps"
