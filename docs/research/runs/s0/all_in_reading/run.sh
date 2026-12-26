# The census of README.md, parts 2 and 3. $0.
F="/root/weak-lab/pilot/e0-time.bps?tables=/root/weak-lab/k20&read=never-all-in+near-all-in&map=1"; X=/root/two-target/release/examples/census; N=${N:-1000}
declare -A WHO=( [outside]="plcp:/root/outside/small/B-small.plcp?tables=/root/outside/data/buckets-200&map=1" [ours]="/root/pairT/lab/mwi-1.bps?tables=/root/pair7/lab/k60&read=never-all-in+near-all-in&map=1" )
one() { local n=$1; shift; [ -s $n.csv ] || $X --file "$F" "$@" --seed 1318584 --sessions $N --hands 300 --price 60 --threads 4 --events $n.csv > $n.txt 2>&1; echo "$(date -u +%H:%M) $n"; }
for w in outside ours; do one $w --table files --tables 0 --five "${WHO[$w]}"; done
for k in formula amateur learned; do one $k --table $k --tables 1316627; done
one folk --table folk --tables 1317849
