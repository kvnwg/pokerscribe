#!/bin/bash
# break.sh FILL OUT: the evenings of README.md. From outside: FULL, SMALL, BOT (files in the form 'FILE?tables=DIR&read=RULES&map=1'), WAYS (joined by commas), PASSES (12 evenings each, from 0), LOCK (10:0.3), SEED, MORE (--price 8: our moves priced).
set -uo pipefail
B=${1:?}; O=${2:?}; LOCK=${LOCK:-10:0.3}
TOLD="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.04&shared=off&door=0.02&log=on&fits=$LOCK"
for pass in ${PASSES:-0}; do for at in ${AT:-small bot}; do [ $at = small ] && x=$SMALL first=0 || x=$BOT first=1000
  to=$O/$at/$pass; mkdir -p "$to"; ways=; for w in ${WAYS//,/ }; do [ -e "$to/${w//:/_}.csv" ] || ways=$ways,$w; done; [ -n "$ways" ] || continue
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --who "${ways#,}" --seed "${SEED:-1321781}" --first $((first + 12 * pass)) --sessions 12 --council "$TOLD" --line "$LOCK" ${MORE:-} --to "$to" >> "$to/said.txt" 2>&1 < /dev/null || { tail -3 "$to/said.txt"; exit 1; }
done; done; echo "all played"
