. ./forms.sh; mkdir -p dis; G='salt=1&home=seat&pays=0.06&credit=900&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03'
S=${S:-16} SEED=${SEED:-1320718} DEALS=${DEALS:-300} O=${O:-dis}; mkdir -p $O; TS=${TS:-1320719}
for d in ${DS:-gives:6 small:1 stabs:10 stabs:100 storms:100}; do n=$O/${d/:/}
 [ -s $n.slots ] || { ./warm3 --file "$F" --council "$G&rise=0.02" --weak $d --tables 1316671 --seed $SEED --sessions $S --hands 100 --write $S --odds $n.odds --threads 4 --out $n.txt > $n.log 2>&1; seq 0 $((S-1)) | awk '{print $1, $1, 100}' > $n.slots; tail -1 $n.log; }
 ./strike2 --file "$F" --council "$G" --settings trap-all,trap6 --seed $TS --deals $DEALS --to $n --notes $n.txt --slots $n.slots --count $S --threads 4 > $n.strike.log 2>&1; date -u +%T; done
./strike2 --file "$F" --council plain --settings trap-all,trap6 --seed $TS --deals $DEALS --to $O/plain --count $S --threads 4 > $O/plain.log 2>&1
