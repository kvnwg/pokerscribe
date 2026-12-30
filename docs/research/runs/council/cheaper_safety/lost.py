"""Five of our councils and one attacker, when councils take each other for strangers: the share of open hands and the bound under the flat price and under F.

    python lost.py FOLDER     FOLDER as for read.py: payers/ and strikes/odds_pairV2.jsonl (how sure five councils are of each other after 5, 10, 20 and 40 hands)
"""
import sys

from read import *

F = sys.argv[1]; pay=booked(Path(F,'payers'))
rows=[json.loads(x) for x in open(F+'/strikes/odds_pairV2.jsonl')]
slots=[rows[i:i+4] for i in range(0,len(rows),4)]
assert all([r['h'] for r in s]==[5,10,20,40] for s in slots)
def measured(rng,n,H=300):
    """councils' own count of the others they can't rule out, by hand; the last look holds for the rest"""
    L=np.array([[(np.array(r['odds']).reshape(5,4)>=GATE).sum(1) for r in s] for s in slots])   # slot, look, council
    pick=L[rng.integers(0,len(L),n)]
    at=np.searchsorted([5,10,20,40],np.arange(H),side='right')-1
    lost=np.where(at[None,:,None]>=0,pick[:,np.maximum(at,0)],0)
    return 5-lost
def forever(p,start):
    def f(rng,n,H=300):
        lost=rng.binomial(4,p,(n,5))
        return 5-np.where((np.arange(H)>=start)[None,:,None],lost[:,None,:],0)
    return f
def comes(p,stretch):
    """a stretch of `stretch` hands somewhere, each pair with such a chance that p of all looks are wrong"""
    def f(rng,n,H=300):
        q=min(1,p*H/stretch); hit=rng.random((n,5,4))<q; a=rng.integers(0,H-stretch+1,(n,5,4)); t=np.arange(H)
        return 5-((hit&(True))[:,None]&(t[None,:,None,None]>=a[:,None])&(t[None,:,None,None]<(a+stretch)[:,None])).sum(3)
    return f
def play(books,many,price,credit,now,keep=None):
    """the share of open council-hands. `keep`: gives back only what was taken in the last so many hands"""
    n,H,_=many.shape; acc=np.full((n,5),float(credit)); given=acc.copy(); used=np.zeros((n,5)); on=0.0
    past=np.zeros((n,5)); hist=[]
    for t in range(H):
        k=many[:,t]; g=books[:,t%books.shape[1]][:,None]
        if now:
            open_=given-k*used>=k*price-1e-12
            used+=price*open_; after=given+g; given=np.where(g>=0,after,np.maximum(after,np.minimum(given,k*used)))
        else:
            open_=acc>=k*price-1e-12; acc=np.maximum(0,acc-k*price*open_+g)
        on+=open_.mean(1)
    return on/H
def both(title,way,price=.13,credit=5.,S=STRIKE['V2'],n=3000):
    out=[]
    for now in (False,True):
        best=None
        for name,(paths,c,e) in pay.items():
            rng=np.random.default_rng(5); many=way(rng,n); b=paths[rng.integers(0,len(paths),n)][:,:300]
            x=play(b,many,price,credit,now).mean()
            hi=100*(x*S[0]-c+1.96*((x*S[1])**2+e**2)**.5); mid=100*(x*S[0]-c)
            if best is None or hi>best[1]: best=(mid,hi,x)
        out.append(best)
    print(f"{title:58} flat: {out[0][0]:+5.1f} ({out[0][1]:+5.1f}) open {out[0][2]:.1%} | F: {out[1][0]:+5.1f} ({out[1][1]:+5.1f}) open {out[1][2]:.1%}")
none=lambda rng,n,H=300: np.full((n,H,5),5)
both('nobody ever lost',none)
both('as measured to hand 40, then for ever',measured)
for p in (.01,.025,.05,.1,.2): both(f'{p:.1%} of the pairs lost from hand 20 to the end',forever(p,20))
for p in (.025,.05): 
    for w in (10,50): both(f'{p:.1%} of the looks wrong, in stretches of {w} hands',comes(p,w))
both('2.5% lost in the last 50 hands only (after 250)',forever(.025,250))
both('10% lost in the last 50 hands only (after 250)',forever(.1,250))
