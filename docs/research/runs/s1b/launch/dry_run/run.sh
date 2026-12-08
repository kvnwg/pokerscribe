#!/bin/bash
# The launch job's dry run on the real engine, at $0 in this container: lab_n (64M) and k10 in
# Mark 3's place, --tiny sizes, S_pf (it has every component). Each step logs to dry/<step>.log.
set -uo pipefail
R=/home/user/pokerscribe
S=/tmp/claude-0/s/632655223684/scratchpad
D=$S/dry
LAB=$S/lab/run/strategy-64000000.bps
WANT=33513e35d9e67cd27234345a571a0eb406728a995bc524b387884e3276f7e144   # retrained here: 4 threads are not repeatable to the bit (blueprint README)
K10=/root/abstraction/k10
export PYTHONPATH=$S/lib
cd $R
: # training already done
echo "training done $(date -u +%T)"
GOT=$(sha256sum $LAB | cut -d' ' -f1)
echo "lab_n sha256 $GOT"
[ "$GOT" = "$WANT" ] || { echo "lab_n is not the registered file"; exit 1; }
(cd engine && cargo build --release --locked -p search --bin search) > $D/build.log 2>&1 || { echo "search build failed"; exit 1; }
SEARCH=$R/engine/target/release/search
COMMON=(--tiny --strategy-name lab_n.bps --strategy-bytes 320796945 --strategy-sha256 $WANT
        --tables-dir $K10 --tables-header $K10 --tables-from $K10 --engine-path $R/engine
        --cargo $(command -v cargo) --leaf-deals 20000 --leaf-seed 7 --pfleaf-deals 20000
        --pfleaf-seed 1301558 --slots 4 --allow-dirty --rustup-home /root/.rustup)
folder() { mkdir -p $D/$1 && ln -f $LAB $D/$1/lab_n.bps; }
job() {  # job CONFIG FOLDER LOG
  python -m tools.s1b_launch.job --config $1 --checkpoint-dir $D/$2 --engine $SEARCH --cores 4 \
    > $D/$3.out 2> $D/$3.err
  echo "$3 exit $? $(date -u +%T)"
}
# 1. The bench: the leaf and pfleaf built by the leaf job, every kind of shard.
python -m tools.s1b_launch.make_config --phase bench --searcher S_pf "${COMMON[@]}" --out $D/bench.json > $D/bench.cfg.out
folder B && job $D/bench.json B bench
python -m tools.s1b_launch.read --config $D/bench.json --results $D/B --out $D/bench.reading.json > /dev/null; echo "bench read $?"
# 2. The leave-one-out: a new machine with the bench's parts (REUSE_ARTIFACTS), nothing built.
python -m tools.s1b_launch.make_config --phase loo --searcher S_pf --bench $D/B "${COMMON[@]}" --out $D/loo.json > $D/loo.cfg.out
folder L && cp $D/B/part-*.leafpart $D/L/ && job $D/loo.json L loo
python -m tools.s1b_launch.read --config $D/loo.json --results $D/L --out $D/loo.reading.json > /dev/null; echo "loo read $?"
# 3. The gate, stopped by SIGTERM once 12 shards are done, then started again.
python -m tools.s1b_launch.make_config --phase gate --searcher S_pf --edge 10 --bench $D/B "${COMMON[@]}" --out $D/gate.json > $D/gate.cfg.out
folder G && cp $D/B/part-*.leafpart $D/G/
python -m tools.s1b_launch.job --config $D/gate.json --checkpoint-dir $D/G --engine $SEARCH --cores 4 > $D/gate1.out 2> $D/gate1.err &
P=$!
while kill -0 $P 2>/dev/null && [ $(ls $D/G/*.done.json 2>/dev/null | wc -l) -lt 12 ]; do sleep 5; done
kill -TERM $P; wait $P; echo "gate first start exit $? with $(ls $D/G/*.done.json | wc -l) done $(date -u +%T)"
job $D/gate.json G gate2
python -m tools.s1b_launch.read --config $D/gate.json --results $D/G --out $D/gate.reading.json > /dev/null; echo "gate read $?"
echo "all done $(date -u +%T)"
