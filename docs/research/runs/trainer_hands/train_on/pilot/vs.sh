#!/bin/bash
# vs.sh SEED DEALS X.bps... : every file against the stranger, both ways round, on the same deals; four shards a file, JOBS (4) at a time. Lines in match/.
cd /root/on; SEED=$1 N=$(($2 / 4)); shift 2; V=/root/hands-target/release/examples/vec_lab; H=/root/hands; SPEC=${SPEC:-spec3.json} S=${S:-$H/S3-4.bps}
for x in "$@"; do n=$(basename $x .bps); for i in 0 1 2 3; do echo "$n $x $i"; done; done | xargs -P ${JOBS:-4} -L 1 sh -c \
  "$V duel --spec $SPEC --rows $H/rows1.bin --second /root/abstraction/k200-second --second-rows $H/rows2.bin --pairs \"\$1:$S@2\" --deals $N --from \$((\$2 * $N)) --seed $SEED --each match/\$0 > match/\$0.\$2.json 2> match/\$0.\$2.err || { echo FAILED \$0 \$2; tail -2 match/\$0.\$2.err; }"
