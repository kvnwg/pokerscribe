#!/bin/bash
# versus.sh NAME X.bps SEED DEALS [SPEC S.bps] : file X against the stranger S, both ways round, 4 shards of one thread. Adds lines to match/NAME.jsonl.
cd /root/hands; mkdir -p match; V=/root/hands-target/release/examples/vec_lab
NAME=$1 X=$2 SEED=$3 N=$(($4 / 4)) SPEC=${5:-spec6.json} S=${6:-S.bps}; rm -f match/$NAME.jsonl
for i in 0 1 2 3; do $V duel --spec $SPEC --rows rows1.bin --second /root/abstraction/k200-second --second-rows rows2.bin --pairs "$X:$S@2" --deals $N --from $((i * N)) --seed $SEED --each match/$NAME > match/$NAME.$i.part 2> match/$NAME.$i.err & done; wait
cat match/$NAME.?.part > match/$NAME.jsonl; [ $(wc -l < match/$NAME.jsonl) = 4 ] && rm -f match/$NAME.?.part match/$NAME.?.err || { echo "MATCH $NAME FAILED"; tail -n 3 match/$NAME.?.err; }
