cd /tmp/claude-0/s/282461850612/scratchpad/brk; F="$(cat ../un/ours.name)"
while [ "$(wc -l < count/log)" -lt 6 ]; do sleep 5; done
$PWD/pair2 --file "$F" --seed 1320706 --sessions 20 --hands 100 --most 1 --out count/pair-most.csv > count/pair-most.txt
for k in formula amateur learned; do ./pair2 --file "$F" --seed 1320706 --sessions 40 --hands 100 --beside $k --tables 1316671 >> count/mend.txt; done
mkdir -p count/right count/wrong; W=books:trap-all:0.5,books:trap-all:1,books:trap-all:2
./planner3 --file "$F" --books 0 --who trap-all,$W --seed 1320707 --sessions 40 --threads 4 --to count/right > count/right.txt
./planner3 --file "$F" --books 0 --guess 7 --who $W --seed 1320707 --sessions 40 --threads 4 --to count/wrong > count/wrong.txt; date -u >> count/log2
