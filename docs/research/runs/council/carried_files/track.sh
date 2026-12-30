#!/bin/bash
# track.sh WHICH GUESS...: README.md's evenings. Before every hand, what the notes and each guess say of every player, whole and cut before the flop, the turn and the river. $0, 4 cores, 10 to 25 minutes; the
# same line goes on where it stopped. WHICH: try (cards that never count), practice or counted. GUESS: big, schoolA ..., or an examiner's word (second, small, out), which is allowed at `try` only.
# TABLES: only these (strong-second strong-small strong-out folk formula amateur learned gut copies). TAG: goes into the rows' name, so that evenings with other guesses lie beside each other; carried.py joins them.
# ROOM: the program; OUT: where the rows go (~/ss/carried); SCHOOLS: the folder of schools.sh (~/ss/schools).
set -uo pipefail
WHICH=${1:?}; shift; ROOM=${ROOM:-$HOME/ss/bin4/examples/room}; O=${OUT:-$HOME/ss/carried}; C=${CARDS:-$HOME/thinker-exam/cards}; W=${SCHOOLS:-$HOME/ss/schools}; mkdir -p "$O"; TABLES=${TABLES:-strong-second strong-small strong-out folk formula amateur learned gut copies}; TAG=${TAG:+.$TAG}; R="read=never-all-in+near-all-in&map=1"
file() { case $1 in
  five) echo "${FIVE:-$HOME/bots/five/strategy.bps}?tables=$C/k200&read=never-all-in+near-all-in+tiny-first&map=1&patch=${PATCH:-$HOME/bots/five/big.patch}?from=1.6";;
  big) echo "${BIG:-$HOME/bots/big-tree/strategy.bps}?tables=$C/k200&$R";;
  second) echo "${SECOND:-$HOME/bots/second/strategy.bps}?tables=$C/k200-second&$R";;
  small) echo "${SMALL:-$HOME/bots/small/strategy.bps}?tables=$C/k10&$R";;
  out) echo "plcp:${OUTSIDE:-$HOME/thinker-exam/B/B-small.plcp}?tables=${OUTSIDE_CARDS:-$HOME/thinker-exam/B/buckets-200}&map=1";;
  school[A-F]) echo "$W/$1/first.small?tables=$W/$1/cards&$R";;      # its first pages, as kit.py packs them
  *) echo "who is $1?" >&2; exit 1;; esac; }
case $WHICH in try) n=${SESSIONS:-8}; card=1321139; exam=180000; folk=160000;; practice) n=24; card=1321107; exam=190000; folk=170000;; counted) n=48; card=1321108; exam=200000; folk=180000;; *) echo "try, practice or counted"; exit 1;; esac
ALSO=; for g in "$@"; do case $WHICH/$g in try/*) ;; */second|*/small|*/out) echo "$g is an examiner and never a guess"; exit 1;; esac; f=$(file "$g") || exit 1; ALSO="$ALSO${ALSO:+;}$g=$f"; done
F=$(file five)
play() { # name, kinds, weak ones, who sits in the other chairs, players, their seed, first session, sessions
  local f=$O/$WHICH-$1$TAG; [ -s "$f.csv" ] && return; case " $TABLES " in *" $1 "*) ;; *) return;; esac
  "$ROOM" --file "$F" --strong "$4" --weak "$3" --table "$5" --tables "$6" --seed $card --first "$7" --sessions "$8" --hands "${HANDS:-300}" --price 0 --threads "${T:-4}" \
    --arms "salt=1&home=seat${2:+&kinds=$2}&moves=off" --also "$ALSO" --also-flat cut --every 1 --track "$f.part" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" || { echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps"; exit 1; }
  echo "$(date -u +%FT%TZ) $WHICH $1$TAG" >> "$O/steps"
}
for x in second small out; do play "strong-$x" "" 0 "$(file $x)" folk 1317859 0 $n; done
S=$(file second); w=$(((n * 5 + 5) / 6))
play folk "" 3 "$S" folk 1317859 $folk $w
play formula TDR 3 "$S" formula 1316671 $exam $w
play amateur GTD 3 "$S" amateur 1316671 $exam $w
play learned GR 3 "$S" learned 1316671 $exam $w
play gut "" 3 "$S" gut 1316671 $exam $w
play copies "" 0 "$F" folk 1317859 1000 $(((n + 2) / 3))
echo "$(date -u +%FT%TZ) $WHICH WHOLE: $TABLES, $*" >> "$O/steps"
