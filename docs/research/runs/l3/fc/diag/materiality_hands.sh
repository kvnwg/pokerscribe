#!/bin/bash
# Materiality by hands (diagnostic, seed 7, not a recorded run): books of stations watched for N hands
# with l3.json's constants, then X frozen on each for 60 hands at stations against S.
S=${S:?the scratch folder holding lab/, wtmain/ (the build checkout), pe_main/ and venv/}
SN="search6:lab_n.bps?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1&preflop=two&mcache=128"
L3=$S/wtmain/docs/research/runs/l3/l3.json
XN="$SN&adapt=on&env=simulator&l3=$L3"
mkdir -p $S/matdiag/books
cd $S/lab
export PYTHONPATH=$S/pe_main
for N in 300 1000 3000; do
  $S/venv/bin/python $S/wtmain/tools/l3_notes.py oracle --x "$XN" --hero "blueprint:lab_n.bps?read=never-all-in+near-all-in&map=1" \
    --table stations --hands $N --seed 7 --out $S/matdiag/books/stations-$N.psbook > $S/matdiag/oracle-$N.out 2>&1
  $S/venv/bin/python $S/wtmain/tools/compare.py --shared-cards "$SN" 60 --base "$XN&frozen=1&book=$S/matdiag/books/stations-$N.psbook" \
    --tables stations --seed 8 --jobs 1 --sessions 10 --save $S/matdiag/play-$N.json > $S/matdiag/play-$N.out 2>&1
  $S/venv/bin/python -c "
import json
r=json.load(open('$S/matdiag/play-$N.json'))['tables']['stations']
seg=sum(s['report']['l3']['segments'] for s in r['x_streams']); rs=sum(s['report']['l3']['restricted_segments'] for s in r['x_streams'])
print('book of $N hands: X frozen, 60 hands:', rs, 'of', seg, 'commits restricted')" >> $S/matdiag/summary.txt
done
