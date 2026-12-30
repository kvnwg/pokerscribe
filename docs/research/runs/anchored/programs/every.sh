#!/bin/bash
# B on every street (../README.md, "B on every street"): the best bot with B on the flop, the turn and the river, against the best bot with B on the river alone. $0, 4 cores.
#   source files.sh first (BIG_FILE, L, B), then: FORKS=... OUT=folder bash every.sh TABLE:SEED:FIRST:COUNT ...      a piece that is there isn't played again
# TABLE: outside, formula, amateur, learned (one chair for both bots, what the first wins more than the second), or fcpa6 and wide-t (the attacker alone against five of each).
# ARMS="every river d": which bots, the first against the second at a table; for the attackers all of them. HANDS a number, PAIRS of play-outs.
# The helpers: HANDS=300 WHOLE=40 at a weak table, HANDS=20 (fcpa6) or 10 (wide-t) with WHOLE=0 PAIRS=100 for an attacker, who wins in small pots.
# OPEN=1: a row says too how much of the difference lies at decisions where the council was open ("open"; needs a forks that knows --open). Nothing else changes.
# SHARE=1: the two bots solve each flop and turn once for both, where they are the same. Only the time is another.
# WHOLE: a hand with fewer big blinds than this in the pot at the flop is looked at less often and counts for more (0: every hand is looked at).
set -uo pipefail
OUT=${OUT:?}; FORKS=${FORKS:?}; T=${T:-4}; ARMS=${ARMS:-every river}; mkdir -p "$OUT"
FILE="${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}?tables=${L:?}/k200&read=never-all-in+near-all-in+tiny-first&map=1"      # word for word as it sat the exam (../../exam/thinker/FROZEN_EVERY_STREET.md)
COUNCIL="council:$FILE&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
STREETS="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
bot() {
  case $1 in
    d)     echo "both:$COUNCIL|over:$STREETS&known=0.01@blueprint:$FILE";;                               # today's best bot
    river) echo "both:$COUNCIL|over:$STREETS&known=0.01&anchor=4&floor=0.0001@blueprint:$FILE";;         # the same, B on the river
    every) echo "both:$COUNCIL|over:$STREETS&anchor=4&floor=0.0001@blueprint:$FILE";;                    # B on all three streets
    *) echo "no bot is called $1" >&2; return 1;;
  esac
}
read -ra arms <<< "$ARMS"
for piece in "$@"; do
  IFS=: read -r name seed first count <<< "$piece"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  a=$(bot "${arms[0]}") && b=$(bot "${arms[1]}") || exit 1
  more=(${OPEN:+--open 1} ${SHARE:+--share 1}) names="more:$a than $b"
  case $name in
    outside) table="strong:${B:?}";;
    formula | amateur | learned) table=$name; more+=(--players 1316700);;
    fcpa6 | wide-t) table=$name names="$a"; for x in "${arms[@]:1}"; do names+=",$(bot "$x")" || exit 1; done;;
    *) echo "no table is called $name"; exit 1;;
  esac
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
  "$FORKS" --plain "blueprint:$FILE" --arms "$names" --table "$table" --seed "$seed" --first "$first" --count "$count" --hands "${HANDS:?}" --pairs "${PAIRS:-300}" --ways all --whole-from "${WHOLE:-20}" --each no --threads "$T" \
    "${more[@]}" > "$f.new" 2> "$f.err" && mv "$f.new" "$f" && rm -f "$f.err" || { echo "$(date -u +%FT%TZ) $piece FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
