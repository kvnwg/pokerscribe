cd ${OUT:?a folder for the raw rows, with strikes/ in it}; T=${T:?engine/target/release of the build}
B="plcp:${B:?the .plcp file}?tables=${TABLES:?the folder of its card groups}"; O='salt=1&home=seat&pays=0.06&credit=7.5'
P="council:$B&salt=1&home=seat&kinds=none&notes=off&gate=off"
$T/examples/gifts --file "$B" --who limps:1 --tables 1316627 --seed 1317159 --sessions 300 --hands 5 --price 100 --shown 400 --threads 12 --out acts_gave.csv > gifts.log 2>&1
echo "gifts ended $? $(date -u +%H:%M)" >> done.log
$T/examples/warm --file "$B" --council "$O" --weak limps:1 --tables 1316627 --seed 1317159 --sessions 100 --hands 5 --write 8 --odds odds_limps1.txt --out notes.txt --threads 12 > warm.log 2>&1
echo "warm ended $? $(date -u +%H:%M)" >> done.log
for s in 0 1 2 3 4 5 6 7; do
  C=$(for i in 1 2 3 4 5; do printf "council:%s&%s&frozen=notes.txt@%s@5," "$B" "$O" $s; done | sed 's/,$//')
  $T/search lbr6 --settings fcpa6 --against "$P" --play "$P" --deals 300 --first-deal $((s*300)) --seed 1317160 --threads 12 --deal-rows strikes/plain_$s.csv > strikes/plain_$s.log 2>&1 &&
  $T/search lbr6 --settings fcpa6 --against "$C" --play "$P" --deals 300 --first-deal $((s*300)) --seed 1317160 --threads 24 --deal-rows strikes/limps1_${s}_5.csv > strikes/limps1_${s}_5.log 2>&1
  echo "strike $s ended $? $(date -u +%H:%M)" >> done.log
done
echo STRIKESEND >> done.log
