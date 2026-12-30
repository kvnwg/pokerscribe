cd /tmp/claude-0/s/282461850612/scratchpad/brk; F="$(cat ../un/ours.name)"; mkdir -p t3; R='salt=1&home=seat&pays=0.19&credit=60&agree=off&bluffs=agree&copies=2&counts=now'
p() { mkdir -p $1; d=$1; shift; ./planner7 --file "$F" --seed 1320714 --threads 4 --to $d "$@" > $d/log 2>&1; }
p t3/five-file --books 0 --who trap-all --sessions 40
for n in 1 2; do for k in formula amateur learned; do p t3/b-file-$n-trap-all/$k --books 0 --who trap-all --beside $k --councils $n --tables 1316671 --sessions 24; done; done
for n in 1 2; do for k in formula amateur learned; do p t3/b-new-$n-trap-all/$k --council "$R" --who fakes:trap-all:small:1 --beside $k --councils $n --tables 1316671 --sessions 24; done; echo "$(date -u +%T) $n" >> t3/log; done
p t3/five-new --council "$R" --who fakes:trap-all:small:1 --sessions 40; echo "$(date -u +%T) five" >> t3/log
