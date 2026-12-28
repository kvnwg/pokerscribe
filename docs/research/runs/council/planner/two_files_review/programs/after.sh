#!/bin/bash
# After the training: one strong stranger among five of ours (block by block), then five outside bots by the plan's own script. $0.
W=/root/run/planner/two; cd $W; P=/root/weak-lab/pilot; until [ -s $P/gr10.txt ] && [ -s $P/td20.txt ]; do sleep 3; done
R="read=never-all-in+near-all-in&map=1"; F="$P/e0-time.bps?tables=/root/weak-lab/k20&$R"; O="salt=1&home=seat"
declare -A WHO=( [B]="plcp:/root/outside/small/B-small.plcp?tables=/root/outside/data/buckets-200&map=1" [k60]="/root/pairT/lab/mwi-1.bps?tables=/root/pair7/lab/k60&$R" )
prices() { [ -s $W/prices.txt ] && return; git -C /root/two-switch fetch -q origin claude/better-reading-1; git -C /root/two-switch show FETCH_HEAD:docs/research/runs/council/two_files/prices.txt > $W/prices.new 2>/dev/null; [ -s $W/prices.new ] && ! grep -q none $W/prices.new && mv $W/prices.new $W/prices.txt; }
pr() { local x; x=$(awk -v n=$1 -v f=$2 '$1 == n && $2 == f { print $3, $4 }' $W/prices.txt 2>/dev/null); [ -n "$x" ] && echo "$x" || { [ $2 = T ] && echo 0.05 0.09 || echo 0.05 0.15; }; }
councils() { C=("$O&pays=0.06&credit=7.5"); local x c p; for x in gr10 td20; do read -r c p <<< "$(pr $x T)"; C+=("$O&pays=$p&credit=7.5&second=$P/$x-time.bps&second-pays=$c"); read -r c p <<< "$(pr $x V)"; C+=("$O&pays=$p&credit=5&agree=off&bluffs=agree&second=$P/$x-time.bps&second-pays=$c"); done; }
turned() { local w=$1 b=$2 n=$3 t=turned/$1.$2; [ -s $t.csv ] && return; prices; councils; /root/two-target/release/examples/turned "$F" "${WHO[$w]}" 1318582 $((b*n)) $n $t.csv 60 "${C[@]}" > $t.part 2> $t.err && mv $t.part $t.txt; echo "$(date -u +%H:%M) $t"; }
strong() { ME=KidQF FILES="gr10 td20" STRONG="$*" STRANGERS=none BOT="${WHO[B]}" bash /root/two-switch/docs/research/runs/council/two_files/two_files.sh $STEPS; }
for s in ${PLAY:?}; do case $s in turned:*) IFS=: read -r _ w b n <<< "$s"; turned $w $b $n;; strong:*) IFS=: read -r _ STEPS b <<< "$s"; STEPS=${STEPS//+/ } strong ${b//+/ };; esac; done
