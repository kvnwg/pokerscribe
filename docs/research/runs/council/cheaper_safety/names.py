"""Somebody who sits with one of ours among four weak players for N hands, and comes back under a new name if N is under 300: bb/100, middle (upper bound), open hands.

    python names.py FOLDER V2 ERROR V0 ERROR     what an open hand is worth to them against V2 and against today's bot (read.py among), FOLDER as for read.py

Two cases: the four others sit down with them, or have been watched before (one possible council from the start). Too good for them: acting weak costs nothing here,
and the council is sure of them after WEAK hands.
"""
import sys

from read import *

F = sys.argv[1]; pay=booked(Path(F,'payers'))
WEAK=5
def paths(name,kind):
    out=[]
    for s in sessions(F,name,kind):
        if len(s)<300: continue
        sure=np.array([[p in h['sure'] for p in range(1,6)] for h in s])
        for p in range(5): out.append(1+(~np.delete(sure,p,1)).sum(1))
    return np.array(out)[:,:300]
def play(many,books,price,credit,now,N):
    n=600; rng=np.random.default_rng(3)
    m=many[rng.integers(0,len(many),n)]; b=books[rng.integers(0,len(books),n)][:,:300]
    given=np.full(n,credit); used=np.zeros(n); acc=np.full(n,credit); on=0.
    for t in range(WEAK,N):
        k=m[:,t]
        if now:
            open_=given-k*used>=k*price-1e-12; used+=price*open_; g=b[:,t-WEAK]; after=given+g; given=np.where(g>=0,after,np.maximum(after,np.minimum(given,k*used)))
        else:
            open_=acc>=k*price-1e-12; acc=np.maximum(0,acc-k*price*open_+b[:,t-WEAK])
        on+=open_.mean()
    return on/N
strikes_={'V2':(float(sys.argv[2]),float(sys.argv[3])),'V0':(float(sys.argv[4]),float(sys.argv[5]))}
forms=[("today's bot, 0.06 credit 7.5",'V0',.06,7.5,False),('V2, flat 0.13 credit 5','V2',.13,5.,False),('F, 0.13 credit 5','V2',.13,5.,True),("today's bot with F",'V0',.06,7.5,True),('F, 0.119 credit 2.5','V2',.119,2.5,True),('F, 0.113 credit 1','V2',.113,1.,True)]
for known in (False,True):
    print('the others are known from before' if known else 'all sit down together (mean of five kinds)')
    for title,name,price,credit,now in forms:
        cells=[]
        for N in (25,50,100,300):
            each=[]
            for kind in KINDS:
                m=np.ones((10,300),int) if known else paths(name,kind)
                a,e=strikes_[name]
                each.append(max(((100*(x*a-c),100*(x*a-c+1.96*((x*e)**2+w**2)**.5),x) for b,c,w in pay.values() for x in [play(m,b,price,credit,now,N)]),key=lambda y:y[1]))
                if known: break
            cells.append(np.mean(each,0))
        print(f'  {title:30}'+' | '.join(f'{N:3} hands {a:+5.1f} ({h:+5.1f}) {x:4.0%}' for N,(a,h,x) in zip((25,50,100,300),cells)))
