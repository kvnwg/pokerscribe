"""both.py: the blocks of several strangers together, each session one figure, bb/100."""
import csv, sys, numpy as np
from collections import defaultdict
def m(v): v=np.array(v); return f"{v.mean():+.2f} ± {v.std(ddof=1)/len(v)**.5:.2f} ({len(v)})"
F=defaultdict(dict); N=defaultdict(float)
for name in sys.argv[1:]:
    rows=[x for x in csv.DictReader(open(name+'.csv')) if x['arm']!='plain']
    for x in rows:
        for k in ('coin','coin1','favourite','favourite where it fell','rest: coin less favourite','die','best','best where it fell','before','flop','turn','river','facing','open','heads up','more','thought','coin at them','coin less thought','whole bot loses','coin on the rest','missl','missr','to weaker','big'): F[k][name,x['session']]=0.
        F['redealt'][name,x['session']]=float(x['redealt'])/3; F['real'][name,x['session']]=float(x['priced'])/3; N['moves']+=int(x['moves'])
    for x in csv.DictReader(open(name+'.look')):
        s=name,x['session']; y=[z.split(':') for z in x['moves'].split(' ')]
        p={z[0]:float(z[1]) for z in y}; said={z[0]:z[2] for z in y}; q1={z[0]:float(z[3]) for z in y}; q2={z[0]:float(z[4]) for z in y}
        if any(a not in p for a in said.values()): continue
        q={a:(q1[a]+q2[a])/2 for a in p}; often=[a for a in p if p[a]>=.2-1e-9]; v0=sum(p[h]*q[h] for h in p)
        v=sum(p[h]*(q[said[h]]-q[h]) for h in p)/3; F['coin'][s]+=v
        fell=any(h!=a for h,a in said.items()); st=['before','flop','turn','river'][int(x['street'])]
        F[st][s]+=v; F['facing' if int(x['bet'])>int(x['ours_in']) else 'open'][s]+=v; F['heads up' if x['live']=='1' else 'more'][s]+=v
        N['turned '+st]+=sum(p[h] for h in p if said[h]!=h)
        if abs(v)*3>5: F['big'][s]+=v
        if len(often)>1:
            top=max(often,key=p.get); f=sum(p[h]*(q[top]-q[h]) for h in often)/3; F['favourite'][s]+=f
            a,b=max(often,key=q1.get),max(often,key=q2.get); best=(sum(p[h]*(q2[a]-q2[h]) for h in p)+sum(p[h]*(q1[b]-q1[h]) for h in p))/6; F['best'][s]+=best
            if fell: F['favourite where it fell'][s]+=f; F['best where it fell'][s]+=best
        t=x.get('thought')
        if t:
            z=[w.split(':') for w in t.split(' ')]; T=sum(float(w[1])*(float(w[2])+float(w[3]))/2 for w in z)
            N['thought spots']+=1; F['thought'][s]+=(T-v0)/3; F['coin at them'][s]+=v; F['coin less thought'][s]+=v-(T-v0)/3
            F['whole bot loses'][s]+=sum(p[h]*(q[said[h]]-T) for h in p if said[h]!=h)/3
        else: F['coin on the rest'][s]+=v
for k,d in F.items():
    if any(d.values()): print(f"{k:28}",m(list(d.values())))
print({k:round(v if 'spots' in k or k=='moves' else 100*v/N['moves'],2) for k,v in N.items()})
