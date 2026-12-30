cd /tmp/claude-0/s/282461850612/scratchpad/brk; F="$(cat ../un/ours.name)"; P=./planner6
A='agree=off&bluffs=agree&copies=2&counts=now'; form() { case $1 in new) echo "salt=1&home=seat&pays=0.19&credit=60&$A";; lent) echo "salt=1&home=seat&pays=0.19&credit=60&$A&lent=1";; today) echo "salt=1&home=seat&pays=0.06&credit=7.5";; esac; }
names() { mkdir -p t2/a-$1; w="--council $(form $1) --who fakes:trap-all:small:1"; [ $1 = file ] && w="--books 0 --who trap-all"
  $P --file "$F" $w --seed 1320711 --sessions 320 --hands 30 --threads 4 --to t2/a-$1 > t2/a-$1/log 2>&1; echo "$(date -u +%T) a-$1" >> t2/log; }
eve() { for k in formula amateur learned; do d=t2/b-$1-$2-$4/$k; mkdir -p $d; w="--council $(form $1) --who fakes:$4:small:1"; [ $1 = file ] && w="--books 0 --who $4"
  $P --file "$F" $w --beside $k --councils $2 --tables 1316671 --seed 1320709 --sessions $3 --threads 4 --to $d > $d/log 2>&1; done; echo "$(date -u +%T) b-$1-$2-$4" >> t2/log; }
mkdir -p t2; for x in "$@"; do ${x//:/ }; done
