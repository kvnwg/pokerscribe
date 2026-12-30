"""The reviewer's own reckoning of PLAN.md's two tables: made-up exams, judged by the exam's own reader (tools/exam/read.py, judge). Normal noise.
  python3 exams.py NAME TURNED_SPREAD TURNED_COST W_VARIANCE W_THINKING OTHER_LIMIT_RULE [REPS]"""
import math,sys,os
import numpy as np
rng=np.random.default_rng(1319417)
STR=np.array([1.19,.93,.93,.93]); WEAK=np.array([1.19,1.65,1.01])
def run(strong,weak,n,nt,turned,wv,other,reps=20000,tl=None,strangers=None,filese=0.0):
    """n hands a table in both tests, nt with five of it. other: 'A','B','C'. wv: how much the small pots' weights add to the variance."""
    tl=strong if tl is None else tl; st=strong if strangers is None else strangers
    n1=n/2; f=math.sqrt(wv)
    s=np.array([strong,st,st,st])+100*STR*f/math.sqrt(n1)*rng.normal(size=(reps,2,4))
    w=weak+100*WEAK*f/math.sqrt(n1)*rng.normal(size=(reps,2,3))
    o=tl+100*turned*f/math.sqrt(nt)*rng.normal(size=(reps,4))
    es=100*f*math.sqrt((STR**2).sum()/n1)/4; ew=100*f*math.sqrt((WEAK**2).sum()/n1)/3; ex=100*f*math.sqrt((STR[1:]**2).sum()/n)/3
    zs=s.mean(2)/es; zw=w.mean(2)/ew; x=s[:,:,1:].mean((1,2))
    win=((zs>=2.5).all(1)&(x/ex>=2))|(zw>=2.5).all(1)
    ok=(w.mean(1)-1.96*100*WEAK*f/math.sqrt(n)>-2).all(1)&(s.mean((1,2))-1.96*es/math.sqrt(2)>-.75)&(x-1.96*ex>-.75)
    e4=100*turned*f/math.sqrt(nt)/2; e3=100*turned*f/math.sqrt(nt*3)
    lim={'A':.75,'B':3}.get(other)
    if lim: good=(o.mean(1)-1.96*e4>-lim)&(o[:,1:].mean(1)-1.96*e3>-lim)
    else: good=(o.mean(1)>-.75)&(o[:,1:].mean(1)>-.75)&(o.mean(1)-1.96*e4>-3)&(o[:,1:].mean(1)-1.96*e3>-3)   # C: the figure itself above -0.75, and its bound above -3
    return (win&ok&good).mean()
def price(n,nt,sec,think,cost5): return (7*n+4*nt*cost5)*sec*think/3600
if __name__=='__main__':
    cases=[(0,0),(1,1),(2,2),(3,3),(1,0),(2,0),(0,2),(3,-3)]
    print('case                 | '+' | '.join(f'{a},{b}' for a,b in cases))
    for nm,turned,cost5,wv,think in (("as the plan has it",2.4,5,1,.5),("small pots' extra noise counted",2.4,5,1.75,.22),("other seating like the first",1.06,1,1,.5),("both",1.06,1,1.75,.22)):
        for o in 'ABC':
            n,nt=100000,30000
            h=price(n,nt,1.58,think,cost5)
            print(f"{nm:32} {o} | "+' | '.join(f"{100*run(a,b,n,nt,turned,wv,o):3.0f}" for a,b in cases)+f" | {h:.0f} core hours ${h*2.342/64:.2f}, ${h*2.342/64*.6/1.58:.2f}")
    print('the other seating truly at -x, else +2 everywhere:')
    for turned,nm in ((2.4,'spread 2.4'),(1.06,'spread 1.06')):
        for o in 'ABC': print(nm,o,' '.join(f"{x}: {100*run(2,2,100000,30000,turned,1,o,tl=x):.0f}" for x in (2,1,0,-.75,-1,-1.5,-2,-3)))
