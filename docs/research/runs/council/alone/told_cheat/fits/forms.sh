#!/bin/bash
# forms.sh FILL OUT [PLAN]: the costume against the two forms of the exam of 30 December (README.md, "The costume against the exam's two forms"). PLAN: the plan of the costume G beside second (flat.py plans), for the way toldG.
# From outside: FULL, SMALL, SECOND (lab files, 'FILE?tables=DIR&read=RULES&map=1'), AT (second small), PASSES of 8 evenings; for tighter.sh also LINE (0.2), COSTUME (0.05:D or plan:D) and its PLAN. READER: the words of a silent reader behind our chair, TO/reads.csv (WHOM_IT_SHUTS.md; fill.rs with reads.patch). FILL: fill.rs of exam.patch on the engine of claude/gifted-hypatia-gvgjrh, 451f69196.
set -uo pipefail
B=${1:?}; O=${2:?}; P=${3:-}
BEST="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03"
OPEN="${BEST/credit=60/credit=900}&rise=0.04&shared=off"      # told, no lock: every hand from about the 5th on is a strike
TOLD="$BEST&rise=0&door=0.02&fits=10:${LINE:-0.2}&shout=1&shared=off"; SAFE="$BEST&rise=0.02"
for at in ${AT:-second small}; do for pass in ${PASSES:-0 1 2 3 4}; do for way in ${WAYS:-told safe free old best}; do
  [ $at = small ] && x=$SMALL first=0 as=0.1 || x=$SECOND first=1000 as=0.05
  to=$O/$at/$pass/$way; [ -e "$to/done" ] && continue; mkdir -p "$to"
  loud="fits:trap-quiet:0:G" knows="--mind 60 --sample 6"
  case $way in
    told) set -- --council "$TOLD&ahead=12:2&trust=10:0.2" --thinks "$TOLD" $knows --who fits:trap-quiet:${COSTUME:-$as:D} ${PLAN:+--plan "$PLAN"};;
    toldG) set -- --council "$TOLD&ahead=12:2&trust=10:0.2" --thinks "$TOLD" $knows --who fits:trap-quiet:plan:G --plan "$P";;
    safe) set -- --council "$SAFE&ahead=12:2&trust=10:0.15" --thinks "$SAFE" $knows --who fits:trap-quiet:$as:D;;
    free) set -- --council "$OPEN&ahead=12:2" --thinks "$OPEN" $knows --who $loud;;
    old) set -- --council "$OPEN" --sample 8 --who $loud;;
    best) set -- --council "$SAFE" --sample 8 --who $loud;;
  esac
  "$B" --file "$FULL" --strangers "$x;$x;$x;$x" --seed "${SEED:-1321674}" --first $((first + 8 * pass)) --sessions ${EVENINGS:-8} "$@" ${READER:+--reader "$READER" --reads "$to/reads.csv"} --to "$to" > "$to/said.txt" 2>&1 < /dev/null && touch "$to/done" || { tail -3 "$to/said.txt"; exit 1; }
done; done; done; echo "all played"
