#!/bin/bash
# "Every street" of README.md on a free machine: $0, 4 cores, 6 GB of memory. What D under today's council wins more if it also gets the council's guess: both bots in one chair, on the same hands.
#   PART=formula|amateur|learned|gut|folk|strangers, FROM and TO: its sessions. The one command stands on README.md; the same command goes on after a stop and plays no session twice.
# It builds in the checkout it stands in, writes in ~/council-guess-files/every, and every ten minutes packs what is there, UNREAD, into docs/research/runs/council_guess/every/ of the
# checkout where the command was given: commit that folder. PART=strangers needs the outside bot's file: STRANGER=.../B-small.plcp and STRANGER_CARDS=.../buckets-200.
# Before the first counted session it plays one of 40 hands on the practice cards and holds it against the first machine's (known/every-PART.jsonl). ONLY_PRACTICE=1 stops there.
set -uo pipefail
PART=${PART:?formula, amateur, learned, gut, folk or strangers}; HOME_REPO=$(git rev-parse --show-toplevel) || exit 1
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd); L=${L:-$HOME/council-guess-files}; T=${T:-4}; PAIRS=300; W=$L/every; mkdir -p "$W"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
[ -s "$FILE" ] || { echo "the bot's file isn't at $FILE: ask the manager"; exit 1; }
[ "$(sha256sum "$FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$FILE is another file"; exit 1; }
BIN=${BIN:-$ROOT/engine/target/release}
[ -n "${NOBUILD:-}" ] || { log "building"; (cd "$ROOT/engine" && cargo build --release -p exam --example forks) || exit 1; }
K=${K:-}; for k in "$HOME"/*/k200 "$HOME"/*/cards/k200 "$L/k200"; do [ -z "$K" ] && [ -s "$k/flop.abs" ] && K=$k; done
[ -n "$K" ] || { K=$L/k200; log "the 200 card groups, 10 minutes"; (cd "$ROOT/engine" && cargo build --release -p abstraction) && "$ROOT/engine/target/release/abstraction-build" build --out "$K.new" --buckets 200 --threads "$T" && mv "$K.new" "$K" || exit 1; }
(cd "$K" && printf '%s  %s\n' 668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc flop.abs 5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e turn.abs 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 river.abs | sha256sum -c --quiet) || { echo "$K: other card groups"; exit 1; }

# The table, whose people sit there, the cards, and the council's kinds that sit out because the table's players come from the same thing (none at gut, folk and the strangers).
case $PART in
  formula) TABLE=formula PLAYERS=1316671 CARDS=1319888 KINDS='&kinds=TDR';;
  amateur) TABLE=amateur PLAYERS=1316671 CARDS=1319889 KINDS='&kinds=GTD';;
  learned) TABLE=learned PLAYERS=1316671 CARDS=1319890 KINDS='&kinds=GR';;
  gut) TABLE=gut PLAYERS=1317350 CARDS=1319891 KINDS=;;
  folk) TABLE=folk:still PLAYERS=1317849 CARDS=1319892 KINDS=;;
  strangers) TABLE="strong:plcp:${STRANGER:?the outside bots file}?tables=${STRANGER_CARDS:?its card groups}" PLAYERS=0 CARDS=1319893 KINDS=
    [ "$(sha256sum "$STRANGER" | cut -c1-8)" = 5f436fba ] || { echo "$STRANGER is another file"; exit 1; };;
  *) echo "no table is called $PART"; exit 1;;
esac
F="$FILE?tables=$K&read=never-all-in+near-all-in+tiny-first&map=1"; COUNCIL="council:$F&salt=1&home=seat&pays=0.06&credit=7.5$KINDS"
D="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@blueprint:$F"
ARM="more:both:hands=posterior:$COUNCIL|$D than both:$COUNCIL|$D"
# The river of two was the first question. So it is looked at only where that one had no table: among the strangers.
UNTIL=turn; [ "$PART" != strangers ] || UNTIL=river
play() { # to, cards, hands, first, count
  "$BIN/examples/forks" --plain "blueprint:$F" --arms "$ARM" --table "$TABLE" --players $PLAYERS --seed "$2" --hands "$3" --first "$4" --count "$5" \
    --pairs "$PAIRS" --whole-from 20 --until $UNTIL --ways own,all --each no --threads "$T" --done "$1" >> "$1" 2>> "$W/err.txt"
}
p=$W/practice-$PART.jsonl
[ -s "$p" ] || { log "practice at $PART, never counted"; : > "$p.now"; play "$p.now" 1319912 40 2990 1 && mv "$p.now" "$p" || { log "practice FAILED: $(tail -c 300 "$W/err.txt")"; exit 1; }; }
# The strangers' file isn't on the first machine, so nothing stands there for them.
[ ! -s "$HERE/known/every-$PART.jsonl" ] && [ "$PART" = strangers ] || [ -n "${FIRST_MACHINE:-}" ] || { python3 "$HERE/every.py" same "$p" "$HERE/known/every-$PART.jsonl" 2>&1 | tee -a "$W/steps.txt"; [ "${PIPESTATUS[0]}" = 0 ] || exit 1; }
[ -z "${ONLY_PRACTICE:-}" ] || exit 0

FROM=${FROM:?its first session, README.md} TO=${TO:?the one after its last}; f=$W/$PART-$FROM.jsonl; touch "$f"
# A stop can cut the last line short: such a line goes, and its session is played again.
python3 - "$f" << 'END' || exit 1
import json, sys
def whole(line):
    try: return line.endswith("\n") and "arms" in json.loads(line)
    except ValueError: return False
lines = [x for x in open(sys.argv[1]) if whole(x)]
open(sys.argv[1], "w").writelines(lines)
END
to=${PACK:-$HOME_REPO/docs/research/runs/council_guess/every}; mkdir -p "$to"
pack() { grep -a '}$' "$f" | gzip -9 -n -c > "$to/$PART-$FROM.jsonl.gz.new" && mv "$to/$PART-$FROM.jsonl.gz.new" "$to/$PART-$FROM.jsonl.gz"; }
log "$PART $FROM to $TO, engine $(git -C "$ROOT" rev-parse --short HEAD)"
play "$f" "${PLAY_CARDS:-$CARDS}" 300 "$FROM" $((TO - FROM)) & playing=$!
trap 'kill $playing 2> /dev/null' INT TERM
while kill -0 $playing 2> /dev/null; do for _ in $(seq 60); do kill -0 $playing 2> /dev/null && sleep "${PACK_EVERY:-10}"; done; pack; log "$PART: $(wc -l < "$f") of $((TO - FROM)) sessions"; done
wait $playing || { log "$PART FAILED: $(tail -c 300 "$W/err.txt")"; exit 1; }
pack; log "PART $PART from $FROM to $TO DONE, unread: commit $to"
