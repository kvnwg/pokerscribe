# The least that calling so often before the flop can have cost, the cheapest hands first: python least.py ROWS HANDS SESSIONS COSTS COSTS (ACCOUNT.md)
import csv,sys
from collections import defaultdict
from statistics import mean,stdev
rows=list(csv.DictReader(open(sys.argv[1]))); hands=int(sys.argv[2]); sess=int(sys.argv[3])
cost=[defaultdict(dict),defaultdict(dict)]
for i,f in enumerate(sys.argv[4:6]):
    for r in csv.DictReader(open(f)): cost[i][r['before'].replace(':',',')][int(r['start'])]=(float(r['count'])/1326,float(r['mean']))
def least(spot,f):
    out=0
    for a,b in ((0,1),(1,0)):
        left,s=f,0
        for c in sorted(cost[a][spot],key=lambda c:cost[a][spot][c][1]):
            p=min(left,cost[b][spot][c][0]); s+=p*cost[b][spot][c][1]; left-=p
            if left<=0: break
        out+=s/2
    return max(out,0)
P={3:'utg',4:'mp',5:'co',0:'btn',1:'sb',2:'bb'}
def spot(r):
    p=P[int(r['place'])]; ra,ca=int(r['raises']),int(r['callers'])
    if ra==0 and ca==0 and p!='bb': return 'first in, '+p
    if ra==0 and ca>=1 and p!='bb': return 'one limper, '+{'mp':'mp','co':'btn','btn':'btn','sb':'sb'}[p]
    if ra==1: return {'mp':'a raise from utg, mp','co':'a raise from utg, btn','btn':'a raise from co, btn','sb':'a raise from co, btn','bb':'a raise from btn, bb'}.get(p)
for s in cost[0]: print(f"{s:24}"+' '.join(f"{f:.0%}:{least(s,f):.3f}" for f in (.05,.1,.2,.3,.5,.75,1)))
seen=set()
sit=defaultdict(lambda:[0,0,0.0])   # kind, player, spot: chances, calls, their true loss
for r in rows:
    if r['street']!='0': continue
    k=(r['kind'],r['session'],r['hand'],r['player'])
    if k in seen: continue
    seen.add(k); s=spot(r)
    if not s: continue
    x=sit[r['kind'],r['session'],r['player'],s]; x[0]+=1
    if r['did']=='c': x[1]+=1; x[2]+=float(r['mean'])
N=hands
for kind in ('formula','amateur','learned'):
    own=defaultdict(float); true=defaultdict(float); pool=defaultdict(lambda:[0,0])
    for (k,s,p,sp),(n,c,l) in sit.items():
        if k!=kind: continue
        own[s,p]+=n*least(sp,c/n); true[s,p]+=l; pool[sp][0]+=n; pool[sp][1]+=c
    v=list(own.values()); t=list(true.values()); players=sess*5
    fair=sum(n*least(sp,c/n) for sp,(n,c) in pool.items())/players
    print(f"{kind}: first calls before the flop truly cost {sum(t)/players*100/N:.1f} a 100 hands; the least by each player's own count {sum(v)/players*100/N:.1f}, by the kind's average player {fair*100/N:.1f}; calls in "+', '.join(f"{sp} {c/n:.0%} of {n}" for sp,(n,c) in sorted(pool.items())))
