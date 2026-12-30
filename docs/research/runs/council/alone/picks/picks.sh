. ./forms.sh; mkdir -p q
cell() { # form few way options seed
D=q/$3/$1$2; [ -e $D/done ] && return; mkdir -p $D; more=; [ $2 = 2 ] && more="--beside formula --councils 2 --tables 1316671"
./planner12 --file "$F" --council "${!1}" --who picks:trap-all:limps:1 $4 $more --seed $5 --sessions 16 --threads 2 --to $D > $D/log 2>&1 && touch $D/done; }
E1="--best 0.29 --lure 1.5 --tidy 0.1"; E2="--best 0.15 --lure 3 --tidy 0.5"
(cell B 5 eager "$E1" 1320715; cell T 5 eager "$E1" 1320715; cell B 5 patient "$E2" 1320715; cell T 5 patient "$E2" 1320715) &
(cell B 2 eager "$E1" 1320716; cell T 2 eager "$E1" 1320716; cell B 2 patient "$E2" 1320716; cell T 2 patient "$E2" 1320716) &
wait
