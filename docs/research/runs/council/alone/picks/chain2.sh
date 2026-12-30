. ./forms.sh; say() { echo "$(date -u +%T) $*" >> chain.log; }
mkdir -p tod; W="salt=1&home=seat&pays=0.06&credit=900"
./warm3 --file "$F" --council "$W" --weak storms:100 --tables 1316671 --seed 1320718 --sessions 8 --hands 100 --write 8 --odds tod/storms100.odds --threads 4 --out tod/storms100.txt > tod/warm.log 2>&1
./strike2 --file "$F" --council "$W" --settings trap6 --seed 1320719 --deals 200 --to tod/storms100 --notes tod/storms100.txt --slots dis/storms100.slots --count 8 --threads 4 > tod/log 2>&1; say today
mkdir -p live/B5 live/plain5; ./planner13 --file "$F" --books 0 --who file,storms:100,gives:6,trap-all --seed 1320721 --sessions 16 --threads 4 --to live/plain5 > live/plain5/log 2>&1
./planner13 --file "$F" --council "$B" --who fakes:trap-all:storms:100:60,fakes:trap-all:gives:6 --seed 1320721 --sessions 16 --threads 4 --to live/B5 > live/B5/log 2>&1; say five
