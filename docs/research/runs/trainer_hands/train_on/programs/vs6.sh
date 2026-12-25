#!/bin/bash
# vs6.sh SEED DEALS NAME=FILE... : six players, 20 card groups: every file against the stranger S20 (its own card tables), both ways round, exact, the same deals for all; four shards a file. Lines in match6/.
cd /root/on; SEED=$1 N=$(($2 / 4)); shift 2; V=/root/hands-target/release/examples/vec_lab; S=${S:-S20.bps}
for x in "$@"; do for i in 0 1 2 3; do echo "${x%%=*} ${x#*=} $i"; done; done | xargs -P 4 -L 1 sh -c \
  "$V duel --spec spec6.json --rows rows20.bin --second /root/abstraction/k20s --second-rows rows20s.bin --pairs \"\$1:$S@2\" --deals $N --from \$((\$2 * $N)) --seed $SEED --each match6/\$0 > match6/\$0.\$2.json 2> match6/\$0.\$2.err || { echo FAILED \$0 \$2; tail -2 match6/\$0.\$2.err; }"
