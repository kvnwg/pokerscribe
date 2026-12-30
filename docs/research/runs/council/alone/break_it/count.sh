cd /tmp/claude-0/s/282461850612/scratchpad/brk; mkdir -p count; X=/home/user/pokerscribe/engine/target/release/examples; F="$(cat ../un/ours.name)"
$X/pair --file "$F" --seed 1320706 --sessions 20 --hands 100 --most 1 --out count/pair-most.csv > count/pair-most.txt
$X/pair --file "$F" --seed 1320706 --sessions 20 --hands 100 --most 0 --out count/pair-less.csv > count/pair-less.txt
for n in 2 3; do for k in formula amateur learned; do
$X/warm --file "$F" --council 'salt=1&home=seat&pays=0.19&credit=60&agree=off&bluffs=agree&copies=2&counts=now' --weak $k --councils $n --tables 1316671 --seed 1320705 --sessions 40 --hands 100,200,300 --write 8 --threads 4 --odds count/$k-$n.odds --out count/$k-$n.notes > count/$k-$n.txt; date -u >> count/log
done; done
