# How often the second file plays, and what its very hands lose, against strong players of other makes. $0.
cd /root/run/planner/two/strong; X=/root/two-target/release/examples; P=/root/weak-lab/pilot; R="read=never-all-in+near-all-in&map=1"
F="$P/e0-time.bps?tables=/root/weak-lab/k20&$R"; O="salt=1&home=seat"; S="second=$P/a20-time.bps&second-pays=0.12"
ARMS="$O&pays=0.06&credit=7.5,$O&pays=0.12&credit=7.5&$S,$O&pays=0.18&credit=5&agree=off&bluffs=agree&$S"
declare -A WHO=( [k60]="/root/pairT/lab/mwi-1.bps?tables=/root/pair7/lab/k60&$R" [k10]="/root/exam-lab/out/s1-480.bps?tables=/root/exam-lab/files/k10&$R" [B]="plcp:/root/outside/small/B-small.plcp?tables=/root/outside/data/buckets-200&map=1" )
for w in ${W:-B k60 k10}; do for b in ${BLOCKS:-0}; do f=$w.$b; [ -s $f.csv ] && continue
$X/room --file "$F" --arms "$ARMS" --table files --tables 0 --five "${WHO[$w]}" --seed 1318579 --first $((b*N)) --sessions $N --hands 300 --price ${PRICE:-60} --threads ${T:-4} --out $f.part > $f.log 2>&1 && mv $f.part $f.csv; echo "$f $(date -u +%H:%M)"; tail -3 $f.log; done; done
