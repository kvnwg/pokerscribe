cd /tmp/claude-0/s/282461850612/scratchpad/brk; F="$(cat ../un/ours.name)"; X=/home/user/pokerscribe/engine/target/release/examples
# waits for the evening with three of ours, or for the first job's time limit
while [ -n "$(pgrep -f 'brk/table.sh names')" ] && ! grep -q b-new-3 t2/log; do sleep 5; done
pkill -f 'brk/table.sh names'; pkill -x planner6; sleep 2; rm -rf t2/b-lent-2-trap-all t2/b-lent-3-trap-all
bash table.sh eve:today:2:8:trap-all eve:lent:2:6:trap-all eve:new:2:8:trap6
A='salt=1&home=seat&pays=0.19&credit=60&agree=off&bluffs=agree&copies=2&counts=now'
mkdir -p c; for k in formula amateur learned; do [ -s c/$k.csv ] || ./room1 --file "$F" --arms "$A,$A&lent=1" --table $k --tables 1316671 --seed 1320713 --sessions 120 --hands 100 --price 60 --threads 4 --out c/$k.csv > c/$k.txt 2>&1; echo "$(date -u +%T) c-$k" >> t2/log; done
