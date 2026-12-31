#!/bin/bash
# same.sh ROOM_BEFORE ROOM_AFTER FILE TABLES OUT [four|exam] [SESSIONS HANDS FIRST THREADS]
# Plays the same evenings with the `room` example of two builds and compares the rows byte for byte. FILE is a .bps, TABLES its search tables.
# four: B, B that plans ahead, both with our file as a fifth plan. exam: the form that sits the exam and two near ones.
set -e
before=$1 after=$2 file="$3?tables=$4&read=never-all-in+near-all-in+tiny-first&map=1" out=$5 form=${6:-four} n=${7:-2} hands=${8:-60} first=${9:-830} threads=${10:-2}
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&rise=0.02&pull=1:1:0.03'
E='salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&shared=off&door=0.02&fits=10:0.3'
case $form in
  four) arms="$B,$B&ahead=12:2,$B&plans=file,$B&plans=file&ahead=12:2" ;;
  exam) arms="$E&rise=0.04&ahead=12:2&trust=10:0.3,$E&rise=0&shout=1&ahead=12:2&trust=10:0.3,$E&rise=0.04&draws=real&ahead=12:2" ;;
esac
mkdir -p "$out"
for t in folk formula learned amateur gut; do
  w=1316671; case $t in formula) c=1320656 ;; amateur) c=1320657 ;; learned) c=1320658 ;; folk) c=1320659 w=1317849 ;; gut) c=1320660 w=1316650 ;; esac
  for x in before after; do
    "${!x}" --file "$file" --arms "$arms" --table $t --tables $w --seed $c --first "$first" --sessions "$n" --hands "$hands" --price 60 \
      --threads "$threads" --out "$out/$x-$form-$t.csv" > "$out/$x-$form-$t.txt" 2>&1
  done
  cmp "$out/before-$form-$t.csv" "$out/after-$form-$t.csv" && echo "$t: the same rows"
done
