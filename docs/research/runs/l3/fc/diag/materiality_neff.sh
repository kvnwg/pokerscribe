#!/bin/bash
# Materiality by hands and by n_eff_min (diagnostic, seeds 7 and 8, not recorded runs).
S=${S:?the scratch folder holding lab/, wtmain/ (the build checkout), pe_main/ and venv/}
SN="search6:lab_n.bps?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1&preflop=two&mcache=128"
mkdir -p $S/matdiag/books $S/matdiag/l3
for n in 3 5; do  # l3.json's copies with another n_eff_min (nothing else changed)
  $S/venv/bin/python -c "
import json; d=json.load(open('$S/wtmain/docs/research/runs/l3/l3.json')); d['l3']['n_eff_min']=float($n)
d['notes']={'status':'diagnostic copy: n_eff_min $n'}; json.dump(d, open('$S/matdiag/l3/l3-n$n.json','w'), indent=2)"
done
cd $S/lab
export PYTHONPATH=$S/pe_main
run() {  # table hands l3file tag
  XN="$SN&adapt=on&env=simulator&l3=$3"
  B=$S/matdiag/books/$1-$2-$4.psbook
  $S/venv/bin/python $S/wtmain/tools/l3_notes.py oracle --x "$XN" --hero "blueprint:lab_n.bps?read=never-all-in+near-all-in&map=1" \
    --table $1 --hands $2 --seed 7 --out $B > $S/matdiag/oracle-$1-$2-$4.out 2>&1
  $S/venv/bin/python $S/wtmain/tools/compare.py --shared-cards "$SN" 60 --base "$XN&frozen=1&book=$B" \
    --tables $1 --seed 8 --jobs 1 --sessions 10 --save $S/matdiag/play-$1-$2-$4.json > $S/matdiag/play-$1-$2-$4.out 2>&1
  $S/venv/bin/python -c "
import json
r=json.load(open('$S/matdiag/play-$1-$2-$4.json'))['tables']['$1']
seg=sum(s['report']['l3']['segments'] for s in r['x_streams']); rs=sum(s['report']['l3']['restricted_segments'] for s in r['x_streams'])
print('$1, book of $2 hands, $4: X frozen 60 hands:', rs, 'of', seg, 'commits restricted')" >> $S/matdiag/summary2.txt
}
L=$S/wtmain/docs/research/runs/l3/l3.json
run stations 500 $L n10
run stations 700 $L n10
run stations 300 $S/matdiag/l3/l3-n5.json n5
run stations 300 $S/matdiag/l3/l3-n3.json n3
run nits 300 $L n10
run nits 1000 $L n10
run nits 300 $S/matdiag/l3/l3-n5.json n5
