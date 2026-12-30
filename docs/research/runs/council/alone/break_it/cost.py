"""What the mend costs one of ours alone: priced changes with lent=1 less without, bb/100, by session. python cost.py FOLDER"""
import csv,sys
from pathlib import Path
def tell(v):
    n=len(v); m=sum(v)/n; return m,(sum((x-m)**2 for x in v)/(n-1)/n)**.5
means=[]
for k in ('formula','amateur','learned'):
    p=Path(sys.argv[1])/f'{k}.csv'
    if not p.exists(): continue
    v={}
    for r in csv.DictReader(open(p)): v.setdefault(int(r['session']),{})[r['arm']]=(100*float(r['priced'])/int(r['hands']),100*float(r['played'])/int(r['hands']),int(r['open']))
    rule=[a for a in next(iter(v.values())) if a!='plain' and 'lent' not in a][0]; lent=[a for a in next(iter(v.values())) if 'lent' in a][0]
    a,b,d=(tell([x[rule][0] for x in v.values()]),tell([x[lent][0] for x in v.values()]),tell([x[lent][0]-x[rule][0] for x in v.values()]))
    c=tell([x[lent][1]-x[rule][1] for x in v.values()]); means.append((a[0],b[0],d))
    print(f"{k}: {len(v)} sessions, first 100 hands: the rule {a[0]:+.1f} ± {a[1]:.1f}, with the mend {b[0]:+.1f} ± {b[1]:.1f}, less {d[0]:+.1f} ± {d[1]:.1f}; in chips {c[0]:+.1f} ± {c[1]:.1f}")
n=len(means); print(f"mean of {n}: the rule {sum(m[0] for m in means)/n:+.1f}, with the mend {sum(m[1] for m in means)/n:+.1f}, less {sum(m[2][0] for m in means)/n:+.1f} ± {sum(m[2][1]**2 for m in means)**.5/n:.1f}")
