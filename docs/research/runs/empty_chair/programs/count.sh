#!/bin/bash
# The counts of ../README.md without the thinking (step 3): the file that practised with N players and ours with dolls on the empty chairs, in the same chair on the same cards. $0.
#   L=folder of train.sh BIN=folder of exam OUT=folder bash count.sh N STRONG WEAK [PARTS=12]
# N: how many sit there. FILES="o6 o6b" plays only these, on the same cards (o6b comes last: it takes longest to train), NAME=b gives such rows a name of their own. STRONG and WEAK: sessions of 300 hands among strangers and at each of the three weak kinds. Every row in parts, so the same command goes on after a stop.
# Read with ../../stack_sizes/programs/read.py. PRACTICE=1: cards that never count, and only how much a session spreads is shown.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; N=$1; STRONG=$2; WEAK=$3; PARTS=${4:-12}; mkdir -p "$OUT"
. "$D/../../stack_sizes/programs/names.sh"
case $N in 5) CARDS=1320895;; 3) CARDS=1320896;; 4) CARDS=1320897;; esac
[ -n "${PRACTICE:-}" ] && CARDS=$((1320910 + N))
case $N in 3) files="o3 o6 o3b e3";; 5) files="o5 o6 e5";; 4) files="o4 o6";; esac
ARMS=$(for f in ${FILES:-$files}; do plain "$f"; done | paste -sd,)
row() { # name, table, seed, sessions
  for ((p = 0; p < PARTS; p++)); do
    f="$OUT/$1-$N${NAME:-}-$(printf %03d $p).json"; [ -s "$f" ] && continue
    "$BIN/exam" play --seed "$3" --table "$2" --chairs "$N" --stream "$CARDS" --arms "$ARMS" --sessions $(($4 / PARTS)) --first $((p * ($4 / PARTS))) --threads "$T" > "$f.part" 2> "$f.err" \
      && mv "$f.part" "$f" && rm -f "$f.err" || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.err")"
  done
  [ -n "${PRACTICE:-}" ] && python3 "$D/../../stack_sizes/programs/read.py" "$OUT" "$1-$N${NAME:-}" | grep -o "sessions, .*\|a session spreads.*"; }
row strong "strong:$(plain "s$N")" 1316601 "$STRONG"
row formula formula 1316672 "$WEAK"; row amateur amateur 1316673 "$WEAK"; row learned learned 1316674 "$WEAK"
echo "$(date -u +%FT%TZ) counted $N: $STRONG among strangers, $WEAK of each weak kind" | tee -a "$OUT/steps.txt"
