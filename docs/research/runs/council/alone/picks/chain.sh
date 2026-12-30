. ./forms.sh
until [ -s dis/plain_trap6_7.csv ]; do sleep 3; done; sleep 5
G='salt=1&home=seat&pays=0.06&credit=900&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03'
say() { echo "$(date -u +%T) $*" >> chain.log; }
st() { # out-folder notes council seed settings
 mkdir -p $1; ./strike2 --file "$F" --council "$3" --settings $5 --seed $4 --deals 200 --to $1/$2 --notes dis/$2.txt --slots dis/$2.slots --count 8 --threads 4 > $1/$2.log 2>&1; say "$1 $2"; }
st dis2 storms100 "$G" 1320720 trap-all,trap6; st dis2 gives6 "$G" 1320720 trap-all,trap6
st agr storms100 "$G&calls=agree" 1320719 trap-all,trap6
mkdir -p live
lv() { # form councils who
 D=live/$1$2; mkdir -p $D; ./planner13 --file "$F" --council "${!1}" --who $3 --beside formula --councils $2 --tables 1316671 --seed 1320721 --sessions 16 --threads 4 --to $D >> $D/log 2>&1; say "$D $3"; }
for n in 1 2; do lv B $n fakes:trap-all:storms:100:60,fakes:trap-all:gives:6; mkdir -p live/plain$n; ./planner13 --file "$F" --books 0 --who file,trap-all,storms:100,gives:6 --beside formula --councils $n --tables 1316671 --seed 1320721 --sessions 16 --threads 4 --to live/plain$n > live/plain$n/log 2>&1; say plain$n; done
lv T 1 fakes:trap-all:storms:100:60
mkdir -p tod; ./warm3 --file "$F" --council "salt=1&home=seat&pays=0.06&credit=900" --weak storms:100 --tables 1316671 --seed 1320718 --sessions 8 --hands 100 --write 8 --odds tod/storms100.odds --threads 4 --out tod/storms100.txt > tod/warm.log 2>&1
./strike2 --file "$F" --council "salt=1&home=seat&pays=0.06&credit=900" --settings trap6,trap-all --seed 1320719 --deals 200 --to tod/storms100 --notes tod/storms100.txt --slots dis/storms100.slots --count 8 --threads 4 > tod/log 2>&1; say today
