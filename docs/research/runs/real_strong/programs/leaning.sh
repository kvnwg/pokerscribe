#!/bin/bash
# The rows of ../LEANING.md: leaning.sh REAL_STRONG HANDS OUT [THREADS]. ONLY="real": only these tables. It needs up to 7 GB of memory for itself. HANDS: the real hands as hands.py writes them. The files in the usual places (~/bots/NAME, ~/abstraction/GROUPS). What is there isn't played again.
# STREET=flop: on the flop, at the real hands alone. STREET=turn: the same question on the turn (OUT is another folder; the hands of the first one may lie there already as NAME.hands, but not those of `thinks`: other people, who think the turn through).
set -uo pipefail
P=$1 H=$2 O=$3 T=${4:-4} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
R="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1" THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2" THINKER=1323124
[ "${STREET:-river}" != flop ] || ONLY=${ONLY:-real}      # the flop is asked at the real hands alone
[ "${STREET:-river}" = river ] || { THINKS="streets=turn+river&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2" THINKER=1323125; }
[ "${STREET:-river}" != flop ] || THINKS="streets=flop+river&live=98/16/s60&stop=0.004&iters=1000/1000/1000&blind=0.2"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$R|$B/five/big-raises.patch?from=1.6" SECOND="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S"
ASKED=$FIVE; for x in near:k60n elder:k60e other:k40o coarse:k12c; do ASKED+=",blueprint:$B/${x%:*}/small.bps?tables=$A/${x#*:}&$R"; done; ASKED+=",over:$THINKS@$FIVE"
LENGTHS=$(python3 -I -c 'import collections, json, sys; c = collections.Counter(json.loads(x)["session"] for x in open(sys.argv[1])); print(",".join(str(c[k]) for k in sorted(c)))' "$H")
deal() { # NAME TABLE SEED
  [ -s "$O/$1.hands" ] || { nice -n 12 "$P" deal --file "$FIVE" --table "strong:$2" --lengths "$LENGTHS" --seed "$3" --threads "$T" > "$O/$1.part" 2> "$O/$1.err" && mv "$O/$1.part" "$O/$1.hands"; } || { echo "$(date -u +%FT%TZ) $1: no hands" >> "$O/steps.txt"; return 1; }
  look "$1" "$O/$1.hands"; }
look() { # NAME HANDS
  local at ended; at=$(date +%s); [ ! -e "$O/$1.done" ] || return 0
  touch "$O/$1.jsonl"; cp "$O/$1.jsonl" "$O/$1.before"
  nice -n 12 "$P" look --hands "$2" --foresee "$ASKED" --threads "$T" --done "$O/$1.before" >> "$O/$1.jsonl" 2>> "$O/$1.err"; ended=$?
  [ $ended != 0 ] || touch "$O/$1.done"
  echo "$(date -u +%FT%TZ) $1: ended with $ended, $(wc -l < "$O/$1.jsonl") sessions, $(($(date +%s) - at)) s" >> "$O/steps.txt"; }
for table in ${ONLY:-real second small thinks outside}; do case $table in
  real) look real "$H";;
  second) deal second "$SECOND" 1323122;;
  small) deal small "blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" 1323123;;
  thinks) deal thinks "over:$THINKS@$SECOND" $THINKER;;
  outside) deal outside "plcp:$(readlink -f "$B/outside")/B-small.plcp?tables=$(readlink -f "$B/outside")/buckets-200" 1323121;;
esac; done
echo "$(date -u +%FT%TZ) THROUGH" >> "$O/steps.txt"
