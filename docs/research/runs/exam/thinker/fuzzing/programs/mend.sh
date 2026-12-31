#!/bin/bash
# The mend for small bets (../MEND.md): is the hole shut, and what does it cost. $0. From anywhere:
#   SEED=1321721 COUNT=120 OUT=... bash mend.sh hole WORD [NUMBERS OF HABITS]       habits against five of our plain file that reads by WORD
#   SEED=1321348 COUNT=8 FIRST=0 OUT=... bash mend.sh whole WORD [NUMBERS]          habits against five of the whole best bot that reads by WORD
#   SEED=1321731 COUNT=100 OUT=... bash mend.sh cost WORD TABLE                     what the whole best bot wins more with WORD than without, one alone at TABLE
# WORD: today, a, b, c, ac, bc. TABLE: formula, amateur, learned, folk, gut, mixed, second, small, bot.
# FILE, MEND, CARDS, BIN as in play.sh (forks with the new words); SECOND, SMALL, BOT and their cards SECOND_CARDS, SMALL_CARDS, BOT_CARDS where the table wants them.
# MANY=1000/2000: the whole bot thinks with three or more in as well (../../../../three_in/INSIDE.md); its rows go to a folder of their own.
# AS=next: the cost is asked of our best bot where it is the only one of ours (../../../told/FROZEN_NEXT.md), since 31 December. Never for hole or whole: there five of ours sit. AS=unplanned: the same without planning ahead (ahead=, trust=), which can be asked about every hand (../STEP3.md).
# OWN: with AS=next, only one part in so many of the hands it could hold is asked about (--own-parts, as in the told exam: planning ahead for every hand takes ten times as long). Its default: weak tables 1326, mixed 4, strong 1; unplanned 1 everywhere.
# HANDS: 500 for habits, 300 for the cost. FIRST: the first table number. A piece that is there isn't played again.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
: "${SEED:?the cards}" "${COUNT:?table numbers}" "${OUT:?a folder}" "${BIN:?where forks is}" "${FILE:?our file}" "${MEND:?its mend}" "${CARDS:?its card groups}"
FIRST=${FIRST:-0} T=${T:-4} what=${1:?hole, whole or cost} word=${2:?today, a, b, c, ac or bc}; shift 2
case ${AS:-} in '') ;; next|unplanned) [ $what = cost ] || { echo "AS=$AS sits alone: only for cost" >&2; exit 1; };; *) echo "AS: next, unplanned or nothing" >&2; exit 1;; esac
reads() {
  case $1 in
    today) echo tiny-first;;
    a) echo small-bets;;
    b) echo tiny-first+small-folds-many;;
    c) echo tiny-first+big-between;;
    ac) echo small-bets+big-between;;
    bc) echo tiny-first+small-folds-many+big-between;;
    *) echo "WORD: today, a, b, c, ac or bc" >&2; return 1;;
  esac
}
file() { echo "patched:blueprint:$FILE?tables=$CARDS&read=never-all-in+near-all-in+$1&map=1|$MEND?from=1.6"; }
whole() {
  local council="council:$FILE?tables=$CARDS&read=never-all-in+near-all-in+$1&map=1&patch=$MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02" hands="" lost=""
  [ -z "${AS:-}" ] || { council="${council%&rise=0.02}&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off"; hands="hands=posterior@river:" lost="&unless=lost"; }
  [ "${AS:-}" != unplanned ] || council=${council/&ahead=12:2&trust=10:0.2/}
  echo "both:$hands$council|over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01${MANY:+&many=$MANY}$lost@$(file "$1")"
}
stranger() { echo "blueprint:$1?tables=$2&read=never-all-in+near-all-in&map=1"; }
new=$(reads "$word") || exit 1
old=$(reads today)
mkdir -p "$OUT"
play() {   # NAME OF THE PIECE, HEAD, then what forks is asked
  local to="$OUT/$1-$(printf %03d $FIRST).jsonl" head=$2; shift 2
  [ -s "$to" ] && return
  { echo "$head"; "$BIN/forks" --plain "$(file $old)" --seed "$SEED" --hands "$HANDS" --first "$FIRST" --count "$COUNT" --each no --detail 1 --threads "$T" "$@" 2> "$to.err"; } > "$to.part" \
    && mv "$to.part" "$to" && rm -f "$to.err" || { echo "FAILED $to" >&2; exit 1; }
  echo "$(date -u +%FT%TZ) $to"
}
case $what in
  hole|whole)
    HANDS=${HANDS:-500}
    if [ $# -gt 0 ]; then NUMBERS=("$@"); elif [ $what = hole ]; then NUMBERS=(t-ours 080 047 124 005 100 g1 g2 g3 g4 g5); else NUMBERS=(t-ours); fi
    arms=""; names=""
    for n in "${NUMBERS[@]}"; do
      rule=$(cat $HERE/habits.txt $HERE/known.txt $HERE/together.txt $HERE/counter.txt | awk -F'\t' -v n="$n" '$1==n{print $2}'); [ -n "$rule" ] || { echo "no habit $n" >&2; exit 1; }
      [[ $rule == *=* ]] || rule="on=$rule"
      arms="$arms,free:trick:$rule:$(file $old)" names="$names,\"$n\""
    done
    table="strong:$(file $new)"; [ $what = hole ] || table="bot:$(whole $new)"
    play "$what-$word" "$(printf '{"against": "%s-%s", "many": "%s", "seed": %s, "hands": %s, "habits": [%s]}' $what $word "${MANY:-}" $SEED $HANDS "${names#,}")" --arms "${arms#,}" --table "$table" --pairs "${PAIRS:-100}" --ways own,all;;
  cost)
    HANDS=${HANDS:-300} t=${1:?a table}; from=() ways=own pairs=50
    case $t in
      formula|learned) table=$t; from=(--players "${PLAYERS:-1316690}" --whole-from 10);;
      amateur) table=$t; from=(--players "${PLAYERS:-1316690}" --whole-from 5);;
      folk) table=folk:still; from=(--players "${PLAYERS:-1317856}" --whole-from 10);;
      gut) table=gut; from=(--players "${PLAYERS:-1317353}" --whole-from 10);;
      mixed) table="mixed:2:formula:$(stranger "${SECOND:?}" "${SECOND_CARDS:?}")"; from=(--players "${PLAYERS:-1316690}" --whole-from 10);;
      second) table="strong:$(stranger "${SECOND:?}" "${SECOND_CARDS:?}")" ways=own,all pairs=100 from=(--whole-from 20);;
      small) table="strong:$(stranger "${SMALL:?}" "${SMALL_CARDS:?}")" ways=own,all pairs=100 from=(--whole-from 20);;
      bot) table="strong:plcp:${BOT:?}?tables=${BOT_CARDS:?}" ways=own,all pairs=100 from=(--whole-from 20);;
      *) echo "TABLE: formula, amateur, learned, folk, gut, mixed, second, small or bot" >&2; exit 1;;
    esac
    if [ -n "${AS:-}" ]; then case $AS-$t in unplanned-*|next-second|next-small|next-bot) own=1;; next-mixed) own=4;; *) own=1326;; esac; from+=(--own-parts "${OWN:-$own}"); fi
    play "cost-$word-$t" "$(printf '{"cost": "%s", "table": "%s", "as": "%s", "own parts": "%s", "many": "%s", "seed": %s, "hands": %s}' $word $t "${AS:-}" "${AS:+${OWN:-${own:-}}}" "${MANY:-}" $SEED $HANDS)" --arms "more:$(whole $new) than $(whole $old)" --table "$table" "${from[@]}" --ways $ways --pairs "${PAIRS:-$pairs}";;
  *) echo "hole, whole or cost" >&2; exit 1;;
esac
