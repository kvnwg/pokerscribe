#!/bin/bash
# cheat.sh UNTIL: step 3 of README.md, not started before step 2 says that the word is worth taking. A perfect cheat acts weak until the gate opens and then strikes, at one of ours that is B or B with `draws=real`, on the same deals, and at our plain file.
# Beside weak players (as ../alone/README.md) and among four strong strangers (as ../alone/among_strangers/README.md), a session a block, until the hour UNTIL (seconds since 1970). The same line goes on after a stop.
# From outside, as in play.sh: FILE, SMALL, SECOND (or empty), LONE (the program), OUT. MACHINE=1/1: the share. TRY=1: tiny blocks on cards that nobody counts.
set -uo pipefail
UNTIL=${1:?}; F="${FILE:?}&read=never-all-in+near-all-in&map=1"; M=${MACHINE:-1/1}; mkdir -p "$OUT/cheat"
ACCOUNT='salt=1&home=seat&pays=0.06&credit=900&agree=off&pull=1:1:0.03&rise=0.02&bluffs=off&sizes=agree'       # B's moves with an account that always covers a hand: what an open hand gives
acting=(1321481 1321483) deals=(1321482 1321484) each=300; [ -z "${TRY:-}" ] || acting=(1321498 1321498) deals=(1321498 1321498) each=${TRY_DEALS:-6}
i=0
for n in $(seq 0 199); do for at in formula amateur learned small second; do
  i=$((i + 1)); [ $(((i - 1) % ${M#*/} + 1)) = "${M%/*}" ] || continue; f=$OUT/cheat/$at-$(printf %03d "$n"); [ ! -e "$f.done" ] || continue
  [ "$(date +%s)" -lt "$UNTIL" ] || exit 0
  case $at in small) x=${SMALL:-} s=1;; second) x=${SECOND:-} s=1;; *) x= s=0;; esac
  if [ $s = 1 ]; then [ -n "$x" ] || continue; x="$x&map=1"; at_=(--strangers "$x;$x;$x;$x"); else at_=(--kind "$at" --tables 1316671); fi
  "${LONE:?}" --file "$F" "${at_[@]}" --council "$ACCOUNT;$ACCOUNT&draws=real" --names old,real --seed ${acting[$s]} --strikes ${deals[$s]} --settings trap6,trap-all,fcpa6 --deals $each --books 1 \
    --first $((1000 * s + n)) --sessions 1 --threads "${T:-$(nproc)}" --out "$f-WAY.csv" > "$f.txt" 2>&1 < /dev/null && date -u +%FT%TZ > "$f.done" || { echo "$(date -u +%T) $at $n FAILED: $(tail -c 200 "$f.txt")" | tee -a "$OUT/steps.txt"; exit 1; }
  [ -z "${TRY:-}" ] || [ "$i" -lt 5 ] || exit 0
done; done
