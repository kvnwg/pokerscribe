. ./forms.sh; mkdir -p rm
for k in formula amateur learned; do
  [ -s rm/$k.csv ] && [ -e rm/$k.done ] && continue
  ./room2 --file "$F" --arms "$B,$B&opens=start" --table $k --tables 1316671 --seed ${SEED:-1320717} --sessions ${S:-48} --hands 300 --price 60 --threads 4 --out rm/$k.csv > rm/$k.txt 2>&1 && touch rm/$k.done
  date -u "+%T $k"
done
