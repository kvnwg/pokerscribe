# the hands behind count.txt: README.md, "The count for the steeper line". count.sh FOLDER 1320591 40, on the lab files of ../among_strangers/files.sh in $W
L=${W:-$HOME/mixed-lab}; R="read=never-all-in+near-all-in&map=1"; F="$L/ours.bps?tables=$L/k60&$R"; O=${1:?}; SEED=${2:?}; N=${3:?}; B=$(git rev-parse --show-toplevel)/engine/target/release/examples/planner
X3="$L/stranger3.bps?tables=$L/k10t&$R"; X4="$L/stranger4.bps?tables=$L/k40t&$R"; KEEPS='&agree=off&pull=1:1:0.03&bluffs=off&sizes=agree'
one() { local to=$O/$1; shift; [ -e "$to/done" ] && return; mkdir -p "$to"; "$B" --file "$F" --books 1 --keeps "$KEEPS" --who trap-all --seed $SEED --hands 300 --threads 4 --to "$to" "$@" > "$to/said.txt" 2>&1 && touch "$to/done"; }
one 3 --beside strangers --strangers "$X3;$X3;$X3;$X3" --first 0 --sessions $N
one 4 --beside strangers --strangers "$X4;$X4;$X4;$X4" --first 1000 --sessions $N

