#!/bin/bash
# play.sh FILL OUT [ROUNDS]: somebody strong who gets up after a strike and comes back under a new name (../README.md, "Their cheat"), in the lab, council alone. Goes on where it stopped.
# FILL: the program fill of comes_back.patch on this branch's engine (cargo build --release -p council --example fill). From outside: FULL (our lab file) and STRANGER (another one, other card groups),
# both as 'FILE?tables=DIR&read=RULES&map=1'. A round is four evenings of 300 hands of each way, all on the same cards. FIRST, SEED and THREADS for the try.
set -uo pipefail
B=${1:?}; O=${2:?}; cd "$(dirname "$0")" || exit 1; mkdir -p "$O"
BEST="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"
TODAY="$BEST&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off"
yes 0.05 | head -n 1 > "$O/costume.txt"; { yes 0.05 | head -n 30; echo 0; } > "$O/strikes.txt"      # what a bit is worth to him, by the hands of his name: in costume, or in costume for 30 hands and then all he can get
for ((k = 0; k < ${3:-6}; k++)); do
  for way in cure:late:costume next:late:costume before:late:costume cure:shut:40:4:strikes next:shut:40:4:strikes before:shut:40:4:strikes free:never:all; do
    form=${way%%:*} plan=${way##*:}; leaves=${way#*:}; leaves=${leaves%:*}; to=$O/$k/$form-$plan; [ -e "$to/done" ] && continue; mkdir -p "$to"
    case $form in cure) words="$TODAY&later=30" who=plan:D;; next) words=$TODAY who=plan:D;; before) words="$BEST&rise=0.02" who=plan:D;; free) words="${BEST/credit=60/credit=900}&rise=0.04&shared=off" who=0:G;; esac
    set --; [ $form = free ] || set -- --plan "$O/$plan.txt"
    "$B" --file "$FULL" --strangers "$STRANGER;$STRANGER;$STRANGER;$STRANGER" --who "fits:trap-quiet:$who" --leaves "$leaves" --council "$words$(case $form in before) ;; free) echo "&ahead=12:2";; *) echo "&ahead=12:2&trust=10:0.2";; esac)" --thinks "$words" --mind 60 --sample 6 \
      --seed "${SEED:-1322890}" --first $((${FIRST:-0} + 4 * k)) --sessions 4 --threads "${THREADS:-4}" "$@" --to "$to" > "$to/said.txt" 2>&1 < /dev/null && touch "$to/done" || { tail -n 3 "$to/said.txt"; exit 1; }
  done
done; echo "all played"
