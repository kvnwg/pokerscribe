#!/bin/bash
# The lab test of ../PLAN.md: full search in pots of two against the plain file, priced at its forks (../../exam/thinker/README.md). $0, one free machine with 4 cores.
#   LIVE=... STOP=... LIVE_TURN=... (the settings PLAN.md names; LIVE_TURN empty: the turn is solved to its end)  FORKS=engine/target/release/examples/forks  OUT=folder for the rows
#   BIG=, A=, B=, O= the players by their full names (blueprint:FILE?tables=DIR&read=never-all-in+near-all-in&map=1, or plcp:FILE?tables=DIR)
#   bash match.sh ROW:FIRST:COUNT ...
# BIG: our best file. A: the coarse lab file. B: the outside bot's small file. O: the stranger. A row needs only the players it names. Any file may be in the small form.
# Every piece of table numbers has its own file and is played once: the same command goes on after a stop. T threads. UNTIL: no new piece after this time. SEED: practice instead of the row's own seed.
set -uo pipefail
FORKS=${FORKS:?}; T=${T:-4}; OUT=${OUT:?}; mkdir -p "$OUT"
FULL="over:streets=flop+turn+river&live=${LIVE:?}${LIVE_TURN:+&live-turn=$LIVE_TURN}&stop=${STOP:?}&iters=1000/1000/1000&blind=0.2"
RIVER="over:streets=river&blind=0.2"
row() { # the file in the seat, the table, the seed, further options
  more= arms=
  case $1 in
    outside)    P=${BIG:?}; TABLE="strong:${B:?}"; S=1318932;;
    strangers)  P=${BIG:?}; TABLE="strong:${O:?}"; S=1318931;;
    formula)    P=${BIG:?}; TABLE=formula; S=1318934; more="--players 1316700";;
    amateur)    P=${BIG:?}; TABLE=amateur; S=1318935; more="--players 1316700";;
    learned)    P=${BIG:?}; TABLE=learned; S=1318936; more="--players 1316700";;
    copies)     P=${BIG:?}; TABLE=strong:same; S=1318933;;
    fine-other) P=${B:?}; TABLE="strong:${O:?}"; S=1318938;;
    coarse)     P=${A:?}; TABLE="strong:${B:?}"; S=1318937;;
    fcpa6)      P=${BIG:?}; TABLE=fcpa6; S=1318940; arms="$FULL@$P";;
    wide-t)     P=${BIG:?}; TABLE=wide-t; S=1318941; arms="$FULL@$P";;
    slow-turn)  P=${BIG:?}; TABLE="strong:${B:?}"; S=1318942
                arms="$FULL@$P,over:streets=flop+turn+river&live=$LIVE&stop=$STOP/0.02&iters=1000/1000/1000&blind=0.2@$P";;
    guess)      P=${BIG:?}; TABLE="strong:${B:?}"; S=1318939
                arms="${FULL%0.2}0.05@$P,$FULL@$P,${FULL%0.2}0.5@$P,$FULL/0.6@$P";;
    told)       P=${BIG:?}; TABLE="strong:${B:?}"; S=1318932      # the hands of `outside`; needs an engine with told.patch
                arms="${FULL%&blind=0.2}&told=$B@$P";;
    *) echo "no row is called $1"; exit 1;;
  esac
}
for piece in "$@"; do
  IFS=: read -r name first count <<< "$piece"; row "$name"; f="$OUT/$name-$first-$count.jsonl"
  [ -s "$f" ] && continue
  [ -n "${UNTIL:-}" ] && [ "$(date -u +%FT%TZ)" \> "$UNTIL" ] && { echo "$(date -u +%FT%TZ) stopped by the clock before $piece" | tee -a "$OUT/steps.txt"; break; }
  echo "$(date -u +%FT%TZ) $piece" >> "$OUT/steps.txt"
  "$FORKS" --plain "$P" --arms "${ARMS:-${arms:-$FULL@$P,$RIVER@$P}}" --table "$TABLE" --seed "${SEED:-$S}" --hands "${HANDS:-20}" --first "$first" --count "$count" --pairs "${PAIRS:-1000}" --ways own,all --threads "$T" $more \
    > "$f.new" 2> "$f.err" && mv "$f.new" "$f" && { grep "^leaves" "$f.err" >> "$OUT/steps.txt"; rm -f "$f.err"; } || { echo "$(date -u +%FT%TZ) $piece FAILED" | tee -a "$OUT/steps.txt"; exit 1; }
done
echo "$(date -u +%FT%TZ) done: $*" >> "$OUT/steps.txt"
