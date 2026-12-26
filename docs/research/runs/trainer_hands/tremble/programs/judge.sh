#!/bin/bash
# judge.sh FOLDER SEED WEAKSEED FILE... : each FOLDER/FILE.bps among strangers (exact, 400,000 deals), at the exam's three weak kinds, and against fcpa6. The same cards for every file. $0.
set -uo pipefail
cd /root/tr; O=$1 SEED=$2 WEAK=$3; shift 3; B=/root/tremble-target/release; V=/root/hands-target/release/examples/vec_lab; R="read=never-all-in+near-all-in"; SPEC=${SPEC:-mwi20.json}
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $O/steps.txt; }
step() { local f=$O/$1; shift; [ -s $f ] && return; "$@" > $O/one 2> $O/one.err && mv $O/one $f && { grep -h marks $O/one.err | sed "s/^{/{\"at\": \"$(basename $f)\", /" >> $O/seen.txt; log "$(basename $f) done"; } || { log "$(basename $f) FAILED: $(tail -c 300 $O/one.err)"; exit 1; }; }
D=${DUEL:-400000}
for x in "$@"; do for i in 0 1 2 3; do echo "$x $i"; done; done | xargs -P 4 -L 1 sh -c "[ -s $O/duel-\$0.\$1.json ] || { $V duel --spec $SPEC --rows /root/on/rows20.bin --second /root/abstraction/k20s --second-rows /root/on/rows20s.bin \
  --pairs \"$O/\$0.bps:S.bps@2\" --deals $((D / 4)) --from \$((\$1 * $((D / 4)))) --seed $SEED --each $O/duel-\$0 > $O/d.\$0.\$1 2> $O/d.\$0.\$1.err && mv $O/d.\$0.\$1 $O/duel-\$0.\$1.json; }"
log "among strangers done"
# The weak kinds: the first file and at most four others at a time (nine at once need more than 15 GB), all groups on the same cards.
BASE=$1; shift; g=0; G=${G:-}; REST=("$@"); set -- "$BASE" "$@"
while [ $((g * 4)) -lt ${#REST[@]} ]; do F="$BASE=$O/$BASE.bps"; for x in "${REST[@]:$((g * 4)):4}"; do F="$F,$x=$O/$x.bps"; done
  for t in formula amateur learned; do step weak-$t.$G$g.json $B/examples/free_check --files "$F" --tables /root/abstraction/k20 --at $t --seed $WEAK --sessions ${SESSIONS:-24000} --threads 4; done; g=$((g + 1)); done
for x in "$@"; do [[ " ${NO_ATTACK:-} " == *" $x "* ]] && continue; step fcpa6-$x.txt $B/lbr6 --against "blueprint:$O/$x.bps?$R" --settings fcpa6 --play "blueprint:S.bps?$R" --deals ${FCPA:-100000} --seed $((SEED + 1)) --players 6 --threads 4 --out $O/fcpa6-$x.json --deal-rows $O/fcpa6-$x.csv; done
log "$O judged"
