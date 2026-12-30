#!/bin/bash
# track.sh WHICH: README.md's evenings. Before every hand, how sure the notes are of every player, by six pairs of floors on the same hands. $0, 4 cores; the same line goes on where it stopped.
# WHICH: try (cards that never count), practice or counted. ROOM: the program; OUT: where the rows go (~/floor/rows).
set -uo pipefail
WHICH=${1:?}; ROOM=${ROOM:-$HOME/floor/bin/room}; O=${OUT:-$HOME/floor/rows}; C=${CARDS:-$HOME/thinker-exam/cards}; B=$HOME/bots; mkdir -p "$O"; R="read=never-all-in+near-all-in"
F="$B/five/strategy.bps?tables=$C/k200&$R+tiny-first&map=1&patch=$B/five/big.patch?from=1.6"
SECOND="$B/second/strategy.bps?tables=$C/k200-second&$R&map=1"; SMALL="$B/stranger/strategy.bps?tables=$C/k10&$R&map=1"
case $WHICH in try) n=2; card=1321580; exam=230000; folk=210000;; practice) n=24; card=1321541; exam=210000; folk=190000;; counted) n=48; card=1321542; exam=220000; folk=200000;; *) echo "try, practice or counted"; exit 1;; esac
play() { # name, kinds, weak ones, who sits in the other chairs, players, their seed, first session, sessions
  local f=$O/$WHICH-$1 arms= w; [ -s "$f.csv" ] && return
  for w in ${LEVELS:-off:1e-3 on:1e-3 off:1e-4 off:1e-5 on:1e-4 on:1e-5}; do arms="$arms${arms:+,}salt=1&home=seat${2:+&kinds=$2}&moves=off&level=$w"; done
  "$ROOM" --file "$F" --strong "$4" --weak "$3" --table "$5" --tables "$6" --seed $card --first "$7" --sessions "$8" --hands "${HANDS:-300}" --price 0 --threads "${T:-4}" \
    --arms "$arms" --every 1 --track "$f.part" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" || { echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/steps"; exit 1; }
  echo "$(date -u +%FT%TZ) $WHICH $1" >> "$O/steps"
}
w=$((n * 5 / 6))
play strong-second "" 0 "$SECOND" folk 1317859 0 $n
play strong-small "" 0 "$SMALL" folk 1317859 0 $n
play folk "" 3 "$SECOND" folk 1317859 $folk $w
play formula TDR 3 "$SECOND" formula 1316671 $exam $w
play amateur GTD 3 "$SECOND" amateur 1316671 $exam $w
play learned GR 3 "$SECOND" learned 1316671 $exam $w
play gut "" 3 "$SECOND" gut 1316671 $exam $w
play copies "" 0 "$F" folk 1317859 1000 $((n / 3))
echo "$(date -u +%FT%TZ) $WHICH WHOLE" >> "$O/steps"
