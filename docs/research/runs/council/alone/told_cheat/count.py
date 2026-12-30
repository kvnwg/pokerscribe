"""In how many hands of an evening are the notes sure enough of a cheat who only strikes, for each line? README.md, "The count for the steeper line".

    python3 count.py FOLDER      the folder of count.sh"""
import csv,glob,math,sys
from collections import defaultdict
from statistics import mean,median,stdev
for f in sorted(glob.glob(sys.argv[1]+'/*/trap-all.csv')):
    by=defaultdict(list)
    for r in csv.DictReader(open(f)): by[r['session']].append(float(r['sure'] or 0))
    at=lambda h: sorted(v[h] for v in by.values())
    print(f.split('/')[-2], len(by),'evenings; sure after 10/30/100/299 (middle, lowest): '+", ".join(f"{median(at(h)):.0f} {at(h)[0]:.0f}" for h in (10,30,100,299)))
    for r in (.0,.02,.04,.5):
        op=[[h for h in range(5,len(v)) if v[h]>=math.log(19)+r*h] for v in by.values()]
        sh=[len(o)/300 for o in op]
        print(f"   rise {r}: may strike in {mean(sh):.1%} ± {stdev(sh)/len(sh)**.5:.1%}, least {min(sh):.0%}; first after {median(o[0] if o else 300 for o in op):.0f} hands")
