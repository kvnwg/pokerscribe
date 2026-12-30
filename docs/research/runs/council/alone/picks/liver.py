import csv,sys,numpy as np
by=lambda f:{(int(x['session']),int(x['hand'])):x for x in csv.DictReader(open(f))}
one=lambda v:'%+.3f ± %.3f (%d)'%(v.mean(),v.std(ddof=1)/len(v)**.5,len(v)) if len(v)>1 else '-'
import os
for cell,n,who in (('B1',1,'fakes_trap-all_storms_100_60'),('B1',1,'fakes_trap-all_gives_6'),('B2',2,'fakes_trap-all_storms_100_60'),('B2',2,'fakes_trap-all_gives_6'),('T1',1,'fakes_trap-all_storms_100_60')):
    f=f'live/{cell}/{who}.csv'
    if not os.path.exists(f) or not os.path.exists(f'live/plain{n}/trap-all.csv'): continue
    a,p=by(f),by(f'live/plain{n}/trap-all.csv'); w=lambda k,c='won':float(a[k][c] or 0)
    d={k:w(k)-float(p[k]['won']) for k in a}; op={k:int(a[k]['open'] or 0) for k in a}; T=60 if 'storms' in who else 0
    first=[k for k in a if k[1]<60]; later=[k for k in a if k[1]>=60]
    S=[k for k in later if op[k]>0]
    opn=sum(op[k] for k in S)/len(a)/n
    print(cell,who[15:],'open later %.2f of all hands'%(len(S)/len(a)),'| strike an open hand',one(np.array([d[k] for k in S])),'| first 60 hands less trap-all',one(np.array([d[k] for k in first])),'| evening chips, a hand',one(np.array([d[k] for k in a])),'| account',np.mean([w(k,'account') for k in later]).round(1),'sure@60 %.0f @299 %.0f'%tuple(np.mean([w(k,'sure') for k in a if k[1]==h]) for h in (60,299)))
