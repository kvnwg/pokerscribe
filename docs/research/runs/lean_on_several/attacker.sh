#!/bin/bash
# The rows of ATTACKER.md: attacker.sh FORKS OUT [FIRST COUNT SEED-SHIFT]. fcpa6, who knows our file by heart, sits alone among five of our bot, sessions of 20 hands, played and priced as in the exam of 31 December (../exam/pieces).
# Bots: today's best, and one for each of FORMS: a share of trust on the four files without the brake (0.5), or as that exam had it, with the brake laid over the plan afterwards (0.5:brake), or MORE_TRUST.md's whole form, three quarters without the brake on the flop too (`trust`), or EQUALS.md's whole forms, half the trust on the flop too and the books choosing among our own moves: `equals` by play-outs, `inside` inside the solve; or words:TRUST:ROUNDS:WORDS for any other. All on the same cards, each row with what he wins more from each bot than from our plain file.
# The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). What is there isn't played again.
set -eu
M=$1 O=$2 FIRST=${3:-0} COUNT=${4:-250} SHIFT=${5:-0} A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" P="$B/five/big-raises.patch?from=1.6"
FILE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$P"
COUNCIL="council:$B/five/small.bps?tables=$A/k200&$T&patch=$P&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off"
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01&unless=lost@$FILE"
FOUR= ASK=; for x in near:k60n elder:k60e other:k40o coarse:k12c; do FOUR="$FOUR&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}" ASK="$ASK&adviser${ASK:+-and}=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done
bot() { # a form, or nothing for today's best
  local free="&lean-known=0" streets=turn+river share=${1:-}; [[ "${1:-}" != *:brake ]] || free=
  [ "${1:-}" != equals ] || { share=0.5 streets=flop+turn+river free="$free&lean-ends=on:flop$ASK&adviser-form=mean&adviser-streets=$streets&adviser-among=0.01&adviser-when=shut"; }
  [ "${1:-}" != trust ] || { share=0.75 streets=flop+turn+river free="$free&lean-ends=on:flop"; }
  [ "${1:-}" != inside ] || { share=0.5 streets=flop+turn+river free="$free&lean-ends=files:flop&lean-pick=0.01"; }
  [[ "${1:-}" != words:* ]] || { IFS=: read -r _ share streets free <<< "$1"; free="&$free"; }      # words:0.75:flop+turn+river:lean-known=0&lean-blank=today: any other form, by its trust, its rounds and its words
  [[ "$free" != *"&three=mean" ]] || free="${free%"&three=mean"}$ASK&adviser-form=mean&adviser-many=only&adviser-when=shut"      # its last word: with three or more in the four files are asked (../strong_map/big_pots)
  echo "both:hands=posterior@river:$COUNCIL${1:+&deals=2&margin=0.7}|over:${1:+lean=${share%:*}$FOUR&lean-streets=$streets&lean-when=shut$free&}$THINK"; }
ARMS=$(bot); for form in ${FORMS:-0.5 0.75}; do ARMS="$ARMS,$(bot "$form")"; done
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
f=$O/fcpa6-$FIRST; [ ! -s "$f.jsonl" ] || exit 0; at=$(date +%s); echo "today ${FORMS:-0.5 0.75}" > "$O/forms.txt"
"$M" --plain "$FILE" --arms "$ARMS" --seed $((1323521 + SHIFT)) --table fcpa6 --hands "${HANDS:-20}" --first "$FIRST" --count "$COUNT" --pairs 100 --ways own,all --whole-from 20 --each no --threads "${THREADS:-4}" \
  > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "from $FIRST: $(($(date +%s) - at)) s" || say "from $FIRST DIED: $(tail -c 200 "$f.txt" | tr '\n' ' ')"
